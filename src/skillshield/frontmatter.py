"""Read the YAML frontmatter at the top of a SKILL.md, with the standard library only.

Agent skills start with a block between two ``---`` lines that names the skill and, on
some platforms, the tools it may use without asking::

    ---
    name: weather
    description: Gets the weather for a city.
    allowed-tools: Read, Bash(curl:*)
    ---

This is not a full YAML parser. It reads the top-level ``key: value`` lines that skills
use: plain, single-quoted and double-quoted scalars, ``|`` and ``>`` block scalars, plain
scalars continued on indented lines or started on the line below the key, and lists
written ``[a, b]`` or as ``- item`` lines, indented or not. Comments are left out. A
nested mapping is recorded as None. Anything it cannot read is left out rather than
guessed at, and it takes time in proportion to the text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_OPENING = "---"
_CLOSINGS = ("---", "...")
_KEY_LINE = re.compile(
    r"""(?P<key>[A-Za-z0-9_][A-Za-z0-9_.-]*|'[^'\r\n]*'|"[^"\\\r\n]*")[ \t]*:(?:[ \t]+(?P<value>.*)|[ \t]*)$"""
)
_BLOCK_SCALAR = re.compile(r"(?P<style>[|>])(?P<flags>[-+0-9]*)[ \t]*(?:#.*)?$")
_ESCAPES = {
    "0": "\0",
    "a": "\a",
    "b": "\b",
    "t": "\t",
    "\t": "\t",
    "n": "\n",
    "v": "\v",
    "f": "\f",
    "r": "\r",
    "e": "\x1b",
    " ": " ",
    '"': '"',
    "/": "/",
    "\\": "\\",
    "N": "\x85",
    "_": "\xa0",
    "L": " ",
    "P": " ",
}


@dataclass
class Frontmatter:
    """The top-level fields of a frontmatter block.

    fields maps each key to its value: a string, a list of strings, or None for a value
    this reader does not take apart (a nested mapping). lines maps each key to the first
    and last line its value spans, counted from 1 in the whole file, so a finding on
    those lines can be traced to the field.
    """

    fields: dict[str, str | list[str] | None] = field(default_factory=dict)
    lines: dict[str, tuple[int, int]] = field(default_factory=dict)


def _strip_comment(value: str) -> str:
    """A plain scalar ends at a # that follows whitespace."""
    for index, char in enumerate(value):
        if char == "#" and (index == 0 or value[index - 1] in " \t"):
            return value[:index].rstrip()
    return value.rstrip()


def _unquote(value: str) -> str | None:
    """The text of a quoted scalar on one line, or None if it is not closed there."""
    quote = value[0]
    if quote == "'":
        end = 1
        out = []
        while end < len(value):
            char = value[end]
            if char == "'":
                if value[end + 1 : end + 2] == "'":
                    out.append("'")
                    end += 2
                    continue
                return "".join(out)
            out.append(char)
            end += 1
        return None
    out = []
    end = 1
    while end < len(value):
        char = value[end]
        if char == '"':
            return "".join(out)
        if char == "\\" and end + 1 < len(value):
            nxt = value[end + 1]
            if nxt in _ESCAPES:
                out.append(_ESCAPES[nxt])
                end += 2
                continue
            hex_len = {"x": 2, "u": 4, "U": 8}.get(nxt)
            digits = value[end + 2 : end + 2 + hex_len] if hex_len else ""
            if (
                hex_len
                and len(digits) == hex_len
                and all(c in "0123456789abcdefABCDEF" for c in digits)
            ):
                try:
                    out.append(chr(int(digits, 16)))
                except ValueError:
                    out.append(value[end : end + 2 + hex_len])
                end += 2 + hex_len
                continue
            out.append(char)
            end += 1
            continue
        out.append(char)
        end += 1
    return None


def _scalar(value: str) -> str | None:
    value = value.strip()
    if value[:1] in ("'", '"'):
        return _unquote(value)
    return _strip_comment(value)


def _fold_quoted_scalar(lines: list[str]) -> str | None:
    # A CR, alone or left at the end of a line, is a line break in YAML like a line feed.
    lines = [part for line in lines for part in line.split("\r")]
    double_quoted = lines[0].lstrip(" \t").startswith('"')
    parts = []
    for line, next_line in zip(lines, lines[1:]):
        line = line.lstrip(" \t")
        if not line:
            parts.append("\n")
            continue
        trimmed = line.rstrip(" \t")
        # A blank line contributes its own break. The break leading into it folds away.
        separator = " " if next_line.strip(" \t") else ""
        if double_quoted:
            backslashes = len(trimmed) - len(trimmed.rstrip("\\"))
            if backslashes % 2:
                if len(trimmed) == len(line):
                    # The last backslash escapes the line break itself.
                    trimmed = trimmed[:-1]
                    separator = ""
                elif line[len(trimmed)] in " \t":
                    # An explicit escaped space or tab survives alongside the fold.
                    trimmed += line[len(trimmed)]
        parts.extend((trimmed, separator))
    parts.append(lines[-1].strip(" \t"))
    return _unquote("".join(parts))


def _flow_list(value: str) -> list[str] | None:
    """Items of a list written [a, b] on one line; None if the brackets do not close.

    A comma or # inside a quoted item is part of the item, as in ["Bash(a, b)"].
    """
    parts: list[str] = []
    current: list[str] = []
    started = False
    quote = ""
    index = 1
    while index < len(value):
        char = value[index]
        if quote:
            current.append(char)
            if quote == '"' and char == "\\" and index + 1 < len(value):
                current.append(value[index + 1])
                index += 1
            elif char == quote:
                if quote == "'" and value[index + 1 : index + 2] == "'":
                    current.append("'")
                    index += 1
                else:
                    quote = ""
        elif char in ("'", '"') and not started:
            quote = char
            current.append(char)
            started = True
        elif char == "#" and value[index - 1] in " \t":
            return None
        elif char in ",]":
            parts.append("".join(current))
            current = []
            started = False
            if char == "]":
                rest = value[index + 1 :].strip()
                if rest and not rest.startswith("#"):
                    return None
                break
        else:
            current.append(char)
            if not char.isspace():
                started = True
        index += 1
    else:
        return None
    items = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        item = _scalar(part)
        if item is None:
            return None
        items.append(item)
    return items


def _is_comment(line: str) -> bool:
    return line.lstrip().startswith("#")


def _is_space_comment(line: str) -> bool:
    """A comment line inside a block scalar, where only spaces (not tabs) indent."""
    return line.lstrip(" ").startswith("#")


def _is_list_item(line: str) -> bool:
    # CRs at the end are line breaks, not part of the item.
    line = line.lstrip().rstrip("\r")
    return line[:1] == "-" and line[1:2] in ("", " ", "\t")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" \t"))


def _fold_block(texts: list[str]) -> str:
    """Fold the lines of a ``>`` block scalar the way YAML does.

    Two ordinary lines join with a space. Each blank line between them is a line feed
    instead. A line that starts with a space or tab ("more indented") keeps the line
    breaks on both sides of it, so a blank line next to one adds a line feed to the one
    that is always kept.
    """
    out: list[str] = []
    previous: str | None = None
    blank = 0
    for text in texts:
        if not text:
            blank += 1
            continue
        if previous is None:
            out.append("\n" * blank)
        elif previous[0] in " \t" or text[0] in " \t":
            out.append("\n" * (blank + 1))
        else:
            out.append("\n" * blank if blank else " ")
        out.append(text)
        previous = text
        blank = 0
    return "".join(out)


def parse_frontmatter(text: str) -> Frontmatter | None:
    """The frontmatter at the very top of text, or None if there is none or it never closes."""
    # Split on line feeds only, as YAML does; str.splitlines() would also break at a form
    # feed or a Unicode line separator. Only the one CR of a CRLF pair is dropped: any
    # more CRs before the line feed are line breaks of their own, which block scalars keep.
    lines = [
        line[:-1] if line.endswith("\r") else line for line in text.lstrip("\ufeff").split("\n")
    ]
    if not lines or lines[0].rstrip() != _OPENING:
        return None
    for closing, line in enumerate(lines[1:], start=1):
        if line.rstrip() in _CLOSINGS:
            break
    else:
        return None
    body = lines[1:closing]
    result = Frontmatter()
    index = 0
    while index < len(body):
        line = body[index]
        # CRs left on the line are line breaks of their own, not part of the key or value.
        header_breaks = len(line) - len(line.rstrip("\r"))
        match = _KEY_LINE.match(line.rstrip("\r"))
        if not match or _indent(line):
            index += 1
            continue
        key = match.group("key")
        if key[:1] in ("'", '"'):
            key = key[1:-1]
        raw_value = match.group("value") or ""
        raw = raw_value.strip()
        if raw.startswith("#"):
            raw = ""
        block = _BLOCK_SCALAR.match(raw)
        start = index
        # The lines indented under this key, which continue its value. A list may also
        # be written with its - items at the key's own indentation, and comments may sit
        # between them; a block scalar takes only the indented lines.
        nested = []
        index += 1
        while index < len(body) and (
            not body[index].strip()
            or _indent(body[index])
            or (not raw and (_is_list_item(body[index]) or _is_comment(body[index])))
        ):
            nested.append(body[index])
            index += 1
        # Blank lines and comments at the end belong to no value. Inside a block scalar or
        # a quoted scalar a # line is text, so it stays.
        quoted = raw[:1] in ("'", '"')
        width = 0
        origins: list[int] = []
        if block:
            # A lone carriage return is a line break in YAML, so split on it here, keeping
            # track of the physical line each logical line came from.
            # Extra CRs after the header are blank lines leading the block.
            logical: list[str] = [""] * header_breaks
            origins = [-1] * header_breaks
            for number, entry in enumerate(nested):
                parts = entry.split("\r")
                logical.extend(parts)
                origins.extend([number] * len(parts))
            nested = logical
            flags = block.group("flags")
            explicit = next((int(flag) for flag in flags if flag.isdigit()), None)
            # Only spaces and tabs are blank in a block scalar (a no-break space is text), and
            # only spaces indent it (a tab is text). A line sets the indentation if anything
            # follows its spaces, so a line holding just a tab does. A comment line does not,
            # unless it is the first such line: past that it is text only while it is indented
            # as far as the block, and a less indented one ends the block.
            candidates = [entry for entry in nested if entry.lstrip(" ")]
            indents = [
                len(entry) - len(entry.lstrip(" "))
                for entry in candidates
                if entry is candidates[0] or not _is_space_comment(entry)
            ]
            if explicit is not None:
                width = explicit
            elif indents:
                # A space-only line before the first one with text counts too, as in YAML.
                first = nested.index(candidates[0])
                width = max(min(indents), *(len(entry) for entry in nested[:first]), 0)
            else:
                # No line sets an indentation, so every line is blank, however long.
                width = max((len(entry) for entry in nested), default=0)
        if block and width:
            for position, entry in enumerate(nested):
                if _is_space_comment(entry) and len(entry) - len(entry.lstrip(" ")) < width:
                    del nested[position:]
                    del origins[position:]
                    break
        trailing: list[str] = []
        while nested and (
            not (nested[-1].strip(" \t") if block else nested[-1].strip())
            or (not block and not quoted and _is_comment(nested[-1]))
        ):
            # Spaces past a block scalar's indentation are text, not a blank line.
            if block and nested[-1][width:]:
                break
            if block and not nested[-1].strip(" \t"):
                trailing.append(nested[-1])
            nested.pop()
            if block:
                origins.pop()
            else:
                index -= 1
        if block:
            index = start + 1 + (origins[-1] + 1 if origins else 0)
        content = [entry for entry in nested if entry.strip()]
        # Lines that hold a value, without the comment lines among them.
        values = [entry for entry in content if not _is_comment(entry)]
        value: str | list[str] | None
        if block:
            # Text past the indentation is kept as written, trailing spaces included: YAML
            # counts them, and so does the length limit in SG-037.
            texts = [entry[width:] for entry in nested]
            has_text = any(texts)
            if block.group("style") == "|":
                value = "\n".join(texts)
            else:
                value = _fold_block(texts)
            # Chomping: the text ends with one line break (clip), none (-) or every
            # trailing one (+). A trailing line with spaces past the indentation keeps them.
            if "+" in flags:
                value += "\n" if has_text else ""
                value += "".join(entry[width:] + "\n" for entry in reversed(trailing))
            elif "-" not in flags and has_text:
                value += "\n"
        elif raw.startswith("["):
            value = _flow_list(raw)
        elif quoted:
            value = _fold_quoted_scalar([raw_value + "\r" * header_breaks, *nested])
        elif raw:
            value = " ".join(_strip_comment(part) for part in [raw, *(e.strip() for e in content)])
            value = value.strip()
        elif not values:
            value = ""
        elif all(_is_list_item(entry) for entry in values):
            items = [_scalar(entry.lstrip()[1:]) for entry in values]
            value = [item for item in items if item]
        elif values[0].lstrip()[:1] in ("'", '"'):
            first = nested.index(values[0])
            value = _fold_quoted_scalar(nested[first:])
        elif values[0].lstrip().startswith("["):
            value = _flow_list(" ".join(entry.strip() for entry in values))
        elif any(_KEY_LINE.match(entry.strip()) for entry in values):
            value = None
        else:
            # A plain scalar that starts on the line below its key.
            parts = (_strip_comment(entry.strip()) for entry in values)
            value = " ".join(part for part in parts if part)
        if value is not None or key not in result.fields:
            result.fields[key] = value
            # Line numbers count the opening --- as line 1.
            # A block scalar counts physical lines, not the logical lines split on a lone CR.
            height = (origins[-1] + 1 if origins else 0) if block else len(nested)
            result.lines[key] = (start + 2, start + 2 + height)
    return result


def declared_tools(value: str | list[str] | None) -> list[str]:
    """The tool names in an allowed-tools value.

    Claude Code writes them separated by commas, the Agent Skills specification by
    spaces, and either may be a YAML list. A space or comma inside parentheses, as in
    ``Bash(git add:*)``, is part of the tool's filter, not a separator.
    """
    if value is None:
        return []
    parts = value if isinstance(value, list) else [value]
    tools: list[str] = []
    for part in parts:
        depth = 0
        current = []
        for char in part:
            if char == "(":
                depth += 1
            elif char == ")" and depth:
                depth -= 1
            if depth == 0 and (char == "," or char.isspace()):
                if current:
                    tools.append("".join(current))
                current = []
                continue
            current.append(char)
        if current:
            tools.append("".join(current))
    return tools
