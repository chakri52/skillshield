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
scalars continued on indented lines, and lists written ``[a, b]`` or as ``- item`` lines.
A nested mapping is recorded as None. Anything it cannot read is left out rather than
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
_BLOCK_SCALAR = re.compile(r"(?P<style>[|>])[-+0-9]*[ \t]*(?:#.*)?$")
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


def _flow_list(value: str) -> list[str] | None:
    """Items of a list written [a, b] on one line; None if the brackets do not close."""
    body = _strip_comment(value)
    if not body.endswith("]"):
        return None
    items = []
    for part in body[1:-1].split(","):
        part = part.strip()
        if not part:
            continue
        item = _scalar(part)
        if item is None:
            return None
        items.append(item)
    return items


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" \t"))


def parse_frontmatter(text: str) -> Frontmatter | None:
    """The frontmatter at the very top of text, or None if there is none or it never closes."""
    # Split on line feeds only (a CR before one is dropped), as YAML does; str.splitlines()
    # would also break at a form feed or a Unicode line separator.
    lines = [line.rstrip("\r") for line in text.lstrip("\ufeff").split("\n")]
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
        match = _KEY_LINE.match(line)
        if not match or _indent(line):
            index += 1
            continue
        key = match.group("key")
        if key[:1] in ("'", '"'):
            key = key[1:-1]
        raw = (match.group("value") or "").strip()
        start = index
        # The lines indented under this key, which continue its value.
        nested = []
        index += 1
        while index < len(body) and (not body[index].strip() or _indent(body[index])):
            nested.append(body[index])
            index += 1
        while nested and not nested[-1].strip():
            nested.pop()
            index -= 1
        content = [entry for entry in nested if entry.strip()]
        value: str | list[str] | None
        block = _BLOCK_SCALAR.match(raw)
        if block:
            width = min((_indent(entry) for entry in content), default=0)
            texts = [entry[width:].rstrip() if entry.strip() else "" for entry in nested]
            if block.group("style") == "|":
                value = "\n".join(texts)
            else:
                # Folded: lines join with spaces, and a blank line starts a new paragraph.
                paragraphs: list[list[str]] = [[]]
                for t in texts:
                    if t:
                        paragraphs[-1].append(t)
                    elif paragraphs[-1]:
                        paragraphs.append([])
                value = "\n".join(" ".join(p) for p in paragraphs if p)
        elif raw.startswith("["):
            value = _flow_list(raw)
        elif raw and raw[0] in ("'", '"'):
            joined = " ".join([raw, *(entry.strip() for entry in content)])
            value = _unquote(joined)
        elif raw:
            value = " ".join(_strip_comment(part) for part in [raw, *(e.strip() for e in content)])
            value = value.strip()
        elif content and all(
            entry.lstrip().startswith("- ") or entry.strip() == "-" for entry in content
        ):
            items = [_scalar(entry.lstrip()[1:]) for entry in content]
            value = [item for item in items if item]
        elif content:
            value = None
        else:
            value = ""
        if value is not None or key not in result.fields:
            result.fields[key] = value
            # Line numbers count the opening --- as line 1.
            result.lines[key] = (start + 2, start + 2 + len(nested))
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
