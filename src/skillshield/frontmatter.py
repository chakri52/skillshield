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

import copy
import re
from dataclasses import dataclass, field

_OPENING = "---"
_CLOSINGS = ("---", "...")
_KEY_LINE = re.compile(
    r"""(?P<key>[A-Za-z0-9_][A-Za-z0-9_.-]*|'[^'\r\n]*'|"[^"\\\r\n]*")[ \t]*:(?:[ \t]+(?P<value>.*)|[ \t]*)$"""
)
# A CR that is followed by something other than another CR is a line break of its own.
# CRs at the end of a line stay with it: block scalars count them as blank lines.
_LONE_CR = re.compile(r"\r(?=[^\r])")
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
            return value[:index].rstrip(" \t")
    return value.rstrip(" \t")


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
    # Only spaces and tabs separate: a no-break space at the end is part of a plain scalar.
    value = value.strip(" \t\r")
    if value[:1] in ("'", '"'):
        return _unquote(value)
    return _strip_comment(value)


def _closing_line(lines: list[str], first: int) -> int | None:
    """Index of the line holding the closing quote of the scalar opening on lines[first].

    One pass over the characters; None if the quote never closes.
    """
    quote = lines[first].lstrip(" \t")[0]
    for number in range(first, len(lines)):
        text = lines[number].lstrip(" \t")
        position = 1 if number == first else 0
        while position < len(text):
            char = text[position]
            if quote == '"' and char == "\\":
                position += 2
                continue
            if char == quote:
                if quote == "'" and text[position + 1 : position + 2] == "'":
                    position += 2
                    continue
                return number
            position += 1
    return None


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


class _OpenScan:
    """Tracks, a line at a time, whether a quoted scalar or flow list is still unclosed.

    It follows the same quoting rules as _unquote and _flow_list but keeps its place, so
    the time it takes is in proportion to the text.
    """

    def __init__(self, text: str) -> None:
        self.flow = text[0] == "["
        self.quote = "" if self.flow else text[0]
        self.started = False
        self.open = True
        self.previous = text[0]
        # Whether the first quote to close ended cleanly: the next thing after it is a , ] #
        # or the end of the line. None until a quote closes. A closing quote followed by
        # plain text (Bash") is not a real closing quote.
        self.clean: bool | None = None
        self.pending = False
        # What follows the ] that closed the list, on its line; set only when one does.
        self.tail = ""
        self.feed(text[1:])

    def feed(self, line: str) -> bool:
        """Read the next line (or the rest of the first one); True while still open."""
        index = 0
        while self.open and index < len(line):
            char = line[index]
            if self.pending and not char.isspace():
                self.pending = False
                self.clean = char in ",]#"
            if self.flow and not self.quote and char == "#" and self.previous in " \t\n":
                break  # a comment runs to the end of its line
            if self.quote == '"' and char == "\\":
                index += 2
                self.previous = "x"
                continue
            if self.quote and char == self.quote:
                if self.quote == "'" and line[index + 1 : index + 2] == "'":
                    index += 2
                    self.previous = "x"
                    continue
                self.quote = ""
                self.open = self.flow
                if not self.flow and self.clean is None:
                    self.tail = line[index + 1 :]  # what a plain scalar's quote is followed by
                if self.clean is None:
                    self.pending = True
            elif self.flow and not self.quote:
                if char in ("'", '"') and not self.started:
                    self.quote = char
                    self.started = True
                elif char == ",":
                    self.started = False
                elif char == "]":
                    self.open = False
                    self.tail = line[index + 1 :]
                elif not char.isspace():
                    self.started = True
            self.previous = char
            index += 1
        self.previous = "\n"
        if self.pending:
            self.pending = False
            self.clean = True  # the closing quote ended its line
        return self.open


def _quote_closes_ahead(
    scan: _OpenScan, body: list[str], start: int, memo: dict[str, tuple[int, int]]
) -> bool:
    """Whether the quote scan is in closes cleanly somewhere in body[start:], before the end.

    The answer depends only on the quote character and the line, so it is remembered in memo:
    a quote that stays open from one line stays open from every later one, and one that closes
    at some line closes for every line before it. That keeps a run of unclosed quotes linear.
    """
    quote = scan.quote
    failed = memo.get("fail:" + quote)
    if failed is not None and start >= failed[0]:
        return False
    closing = memo.get("ok:" + quote)
    if closing is not None and closing[0] <= start <= closing[1]:
        return True
    rejected = memo.get("bad:" + quote)
    if rejected is not None and rejected[0] <= start <= rejected[1]:
        return False
    probe = copy.copy(scan)
    # Only a closing quote met during this lookahead counts, not one the scan already saw.
    probe.clean = None
    probe.pending = False
    for number in range(start, len(body)):
        if body[number].strip():
            probe.feed(body[number])
            if probe.clean is not None:
                # Only the first closing quote counts. One followed by plain text, like the
                # quote opening the next field's list, is not the end of this scalar.
                if not probe.flow and probe.tail.strip()[:1] not in ("", "#"):
                    # Text after the closing quote: not the end of this scalar. Every start
                    # up to this line meets the same first closing quote, so remember it.
                    memo["bad:" + quote] = (start, number)
                    return False
                if probe.clean and _list_closes_ahead(probe, body, number + 1, memo):
                    memo["ok:" + quote] = (start, number)
                    return True
                memo["bad:" + quote] = (start, number)
                return False
    memo["fail:" + quote] = (start, start)
    return False


def _list_closes_ahead(probe: _OpenScan, body: list[str], number: int, memo: dict) -> bool:
    """Whether a flow list whose quote just closed is itself closed by a ] before the end.

    A key-looking line is text of the list only if the list can end after it. Where the scan
    stands at the start of a line is all that decides the rest, so each line is read once per
    state it is reached in, and the answer for every line passed is remembered in memo.
    """
    if not probe.flow:
        return True
    seen: list[str] = []
    result = False
    while True:
        if not probe.open:
            # A ] only ends the list if nothing but a comment follows it on its line.
            rest = probe.tail.strip()
            result = not rest or rest.startswith("#")
            break
        if number >= len(body):
            break
        if (
            not probe.quote
            and body[number].strip()
            and _indent(body[number]) == 0
            and _KEY_LINE.match(body[number].rstrip("\r"))
        ):
            break  # outside a quote, a key line starts the next field, so the list is unclosed
        if body[number].strip():
            key = f"list:{number}:{probe.quote}:{probe.started}"
            known = memo.get(key)
            if known is not None:
                result = bool(known[0])
                break
            seen.append(key)
            probe.feed(body[number])
        number += 1
    for key in seen:
        memo[key] = (int(result), 0)
    return result


def _flow_list(value: str) -> list[str] | None:
    """Items of a list written [a, b], on one line or over several joined with line feeds.

    None if the brackets do not close.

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
        elif char == "#" and value[index - 1] in " \t\n":
            # A comment runs to the end of its line, which only a list over several lines has.
            end = value.find("\n", index)
            if end < 0:
                return None
            index = end
            continue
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
        if part[0] == '"' or part[0] == "'":
            # A quoted item may run over lines: fold them as YAML does, so a backslash at
            # the end of a line in a double-quoted item joins the lines with nothing.
            item = _fold_quoted_scalar(part.split("\n"))
        else:
            item = _scalar(" ".join(p.strip() for p in re.split("[\r\n]", part) if p.strip()))
        if item is None:
            return None
        items.append(item)
    return items


def _join_flow(first: str, breaks: int, lines: list[str]) -> str:
    """The lines of a flow list joined with line feeds, for _flow_list to take apart.

    Only the indentation is dropped. Spaces and CRs at the end of a line are kept, since
    inside a quoted item they are text or line breaks, and a line that looks like a comment
    may be inside quotes too, so _flow_list decides which of them are comments.
    """
    head = first.lstrip(" \t") + "\r" * breaks
    return "\n".join([head, *(line.lstrip(" \t") for line in lines)])


def _continues_item(entry: str, depth: int) -> bool:
    """Whether a line belongs to a block-list item whose quote is still open.

    A blank line does, wherever it is. So does a line indented deeper than the dash, and one
    at the dash's own indentation unless it starts the next item.
    """
    if _blank(entry):
        return True
    indent = _indent(entry)
    return indent > depth or (indent == depth and not _is_list_item(entry))


def _block_list(lines: list[str]) -> list[str] | None:
    """Items of a ``- item`` list, where a quoted item may run on over more indented lines.

    None if a line is neither an item, a comment, a blank line nor the continuation of an
    item's open quote; the caller then reads the lines as before. A quote still open at the
    end drops that last item and keeps the ones before it, as an unclosed quote in the
    middle does; if it is the only item there is nothing to keep and the result is None too.
    """
    groups: list[list[str]] = []
    scan: _OpenScan | None = None
    depth = 0
    lookahead: dict[str, tuple[int, int]] = {}
    for number, entry in enumerate(lines):
        if (
            scan is not None
            and scan.open
            and (
                _continues_item(entry, depth)
                # If the quote closes further on, every line up to it is text, whatever its
                # indentation, a field-looking one too. One that never closes leaves a dash at
                # the item's indentation to start the next item.
                or _quote_closes_ahead(scan, lines, number, lookahead)
            )
        ):
            groups[-1].append(entry)
            if not _blank(entry):
                scan.feed(entry)
            continue
        if scan is not None and scan.open:
            if not (_indent(entry) == depth and _is_list_item(entry)):
                return None
            groups.pop()  # the next item starts: the unclosed one is dropped, not its neighbours
        if _blank(entry) or _is_comment(entry):
            continue
        if not _is_list_item(entry):
            return None
        text = entry.lstrip(" \t")[1:]
        depth = _indent(entry)
        groups.append([text])
        head = text.strip(" \t\r")
        scan = _OpenScan(head) if head[:1] in ("'", '"') else None
    if scan is not None and scan.open:
        if len(groups) < 2:
            return None
        groups.pop()
    items = []
    for group in groups:
        item = _scalar(group[0]) if len(group) == 1 else _fold_quoted_scalar(group)
        if item:
            items.append(item)
    return items


def _fold_plain(lines: list[str]) -> str:
    """Fold the lines of a plain scalar the way YAML does.

    One line break between two lines of text is a space. Each further break, a blank line,
    is a line feed instead: n breaks in a row make n - 1 line feeds. A lone CR counts as a
    break, and comment lines are left out. Leading and trailing blank lines are dropped.
    """
    out: list[str] = []
    blank = 0
    for line in (part for entry in lines for part in entry.split("\r")):
        text = line.strip(" \t")
        if not text:
            blank += 1
        elif not _is_comment(text):
            if out:
                out.append("\n" * blank if blank else " ")
            out.append(_strip_comment(text))
            blank = 0
    return "".join(out)


def _is_comment(line: str) -> bool:
    return line.lstrip(" \t").startswith("#")


def _blank(line: str) -> bool:
    """Whether a line holds only spaces, tabs and CRs; a no-break space is text."""
    return not line.strip(" \t\r")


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
    # feed or a Unicode line separator. Only the one CR of a CRLF pair is dropped. A CR with
    # text after it is a line break too (a file may use CRs alone), so it splits the line,
    # and physical remembers which line feed separated line each came from. CRs left at the
    # end of a line are line breaks of their own, which block scalars keep.
    lines: list[str] = []
    physical: list[int] = []
    # In a file with no line feeds at all the CRs are its line breaks, so each part of a line
    # is a line of its own, and CRs left at the end of one are blank lines after it.
    cr_only = "\n" not in text
    counted = 0
    for number, raw_line in enumerate(text.lstrip("\ufeff").split("\n")):
        if raw_line.endswith("\r"):
            raw_line = raw_line[:-1]
        for part in _LONE_CR.split(raw_line):
            lines.append(part)
            physical.append(counted if cr_only else number)
            counted += 1 + len(part) - len(part.rstrip("\r"))
    if lines[0].rstrip() != _OPENING:
        return None
    for closing, line in enumerate(lines[1:], start=1):
        if line.rstrip() in _CLOSINGS:
            break
    else:
        return None
    body = lines[1:closing]
    # The line of the file, counted from 1, that each line of the body is on.
    body_lines = [number + 1 for number in physical[1:closing]]
    result = Frontmatter()
    lookahead: dict[str, tuple[int, int]] = {}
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
        raw = raw_value.strip(" \t")
        if raw.startswith("#"):
            raw = ""
        block = _BLOCK_SCALAR.match(raw)
        start = index
        # The lines indented under this key, which continue its value. A list may also
        # be written with its - items at the key's own indentation, and comments may sit
        # between them; a block scalar takes only the indented lines.
        nested = []
        index += 1
        # A quoted scalar or a flow list that is still open at the end of its line goes on
        # past a lone CR even without indentation, as it did before CRs split lines. A
        # flow list also takes an unindented line that is a comment or not a key line, but
        # never a key line, so the next field survives an unclosed list. All of this stops
        # once the scalar or list closes.
        scan = _OpenScan(raw) if raw[:1] in ("'", '"', "[") and not block else None
        is_open = scan is not None and scan.open
        is_flow = raw[:1] == "["
        closed_at = -1  # how many lines it took to close the list
        decided = False  # whether the first line below an empty key has been looked at
        item_depth = -1  # the indentation of the dash of a block item whose quote is open
        while index < len(body):
            entry = body[index]
            if not (
                _blank(entry)
                or _indent(entry)
                or (not raw and (_is_list_item(entry) or _is_comment(entry)))
                or (
                    is_open
                    and (
                        # Inside a quote of a flow list, a key-looking line is text only if
                        # the quote closes further on; a quote that never closes ends at the
                        # line, so the next field survives. Outside a quote it is the next
                        # field, even on the same physical line.
                        (
                            is_flow
                            and scan.quote
                            and (
                                not _KEY_LINE.match(entry.rstrip("\r"))
                                or _quote_closes_ahead(scan, body, index, lookahead)
                            )
                        )
                        or (
                            is_flow
                            and (_is_comment(entry) or not _KEY_LINE.match(entry.rstrip("\r")))
                        )
                        or (
                            not is_flow
                            and not raw
                            and (
                                not _KEY_LINE.match(entry.rstrip("\r"))
                                or _quote_closes_ahead(scan, body, index, lookahead)
                            )
                        )
                        or (
                            not is_flow
                            and body_lines[index] == body_lines[index - 1]
                            # The same physical line goes on only while the quote can still
                            # close; a key-looking line after an unclosed quote is a field.
                            and (
                                not _KEY_LINE.match(entry.rstrip("\r"))
                                or _quote_closes_ahead(scan, body, index, lookahead)
                            )
                        )
                    )
                )
            ):
                break
            nested.append(entry)
            if (
                is_open
                and item_depth >= 0
                and _is_list_item(entry)
                and _indent(entry) == item_depth
                and not _quote_closes_ahead(scan, body, index, lookahead)
            ):
                # A dash after an unclosed quoted item starts the next item, which is read
                # from its own quote, so the lines below it may continue it.
                item = entry.strip(" \t\r")[1:].strip(" \t")
                scan = _OpenScan(item) if item[:1] in ("'", '"') else None
                is_open = scan is not None and scan.open
                item_depth = _indent(entry) if scan else -1
            elif is_open and not _blank(entry):
                is_open = scan.feed(entry)
                if not is_open:
                    closed_at = len(nested)
            elif not raw and not _blank(entry) and not _is_comment(entry):
                # A flow list that starts on the line below its key is tracked from here, so
                # its unindented lines are taken, but never a key line.
                head = entry.strip(" \t\r")
                if not decided:
                    decided = True
                    if head[:1] == "[":
                        scan = _OpenScan(head)
                        is_flow = True
                        is_open = scan.open
                if not is_flow and _is_list_item(entry):
                    # A quoted item of a block list may run on past its line, so its
                    # continuation lines are tracked like a flow list's.
                    item = head[1:].strip(" \t")
                    if item[:1] in ("'", '"'):
                        scan = _OpenScan(item)
                        is_open = scan.open
                        item_depth = _indent(entry) if is_open else -1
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
        if not raw and not block:
            # A list that starts on the line below its key: find the line that closes it.
            first = next(
                (n for n, e in enumerate(nested) if not _blank(e) and not _is_comment(e)), -1
            )
            if first >= 0 and nested[first].lstrip()[:1] == "[":
                nested_scan = _OpenScan(nested[first].strip(" \t\r"))
                for number in range(first + 1, len(nested)):
                    if not nested_scan.open:
                        break
                    if not _blank(nested[number]) and not nested_scan.feed(nested[number]):
                        closed_at = number + 1
        # A quoted scalar may also start on the first value line below its key. Then a #
        # line up to its closing quote is text, and only lines after that can be comments.
        keep_through = -1
        if not block and not raw:
            opening = next(
                (n for n, e in enumerate(nested) if not _blank(e) and not _is_comment(e)), None
            )
            if opening is not None and nested[opening].lstrip(" \t")[:1] in ("'", '"'):
                close = _closing_line(nested, opening)
                keep_through = len(nested) - 1 if close is None else close
        trailing: list[str] = []
        while nested and (
            (not nested[-1].strip(" \t") if block else _blank(nested[-1]))
            or (
                not block
                and not quoted
                and _is_comment(nested[-1])
                # A line that looks like a comment but closes the list sits inside a quote.
                and len(nested) != closed_at
                and len(nested) - 1 > keep_through
            )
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
        content = [entry for entry in nested if not _blank(entry)]
        # Lines that hold a value, without the comment lines among them.
        values = [entry for entry in content if not _is_comment(entry)]
        value: str | list[str] | None
        block_items = _block_list(nested) if not raw and values else None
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
            if value is None and content:
                # The list may run on over the indented lines below, to its closing bracket.
                value = _flow_list(_join_flow(raw_value, header_breaks, nested))
        elif quoted:
            value = _fold_quoted_scalar([raw_value + "\r" * header_breaks, *nested])
        elif raw:
            value = _fold_plain([raw + "\r" * header_breaks, *nested])
        elif not values:
            value = ""
        elif block_items is not None:
            value = block_items
        elif all(_is_list_item(entry) for entry in values):
            items = [_scalar(entry.lstrip()[1:]) for entry in values]
            value = [item for item in items if item]
        elif values[0].lstrip()[:1] in ("'", '"'):
            first = nested.index(values[0])
            value = _fold_quoted_scalar(nested[first:])
        elif values[0].lstrip().startswith("["):
            first = nested.index(values[0])
            value = _flow_list(_join_flow(nested[first], 0, nested[first + 1 :]))
        elif any(_KEY_LINE.match(entry.strip()) for entry in values):
            value = None
        else:
            # A plain scalar that starts on the line below its key.
            value = _fold_plain(nested)
        if value is not None or key not in result.fields:
            result.fields[key] = value
            # Line numbers count the opening --- as line 1.
            # A block scalar counts physical lines, not the logical lines split on a lone CR.
            height = (origins[-1] + 1 if origins else 0) if block else len(nested)
            result.lines[key] = (body_lines[start], body_lines[start + height])
    return result


def source_lines(text: str) -> list[str]:
    """The lines of a file as parse_frontmatter numbers them: split at line feeds, or at CRs in
    a file that has no line feed."""
    text = text.lstrip("\ufeff")
    return text.split("\r" if "\n" not in text else "\n")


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
