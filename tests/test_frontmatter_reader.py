"""Tests for the frontmatter reader: the YAML forms skills write their fields in."""

import pytest

from skillshield.frontmatter import parse_frontmatter


def _fields(*lines):
    return parse_frontmatter("\n".join(["---", *lines, "---", ""])).fields


def test_a_comma_inside_a_quoted_flow_item_stays_in_the_item():
    assert _fields('allowed-tools: ["Bash(git status:*, git diff:*)", Bash]') == {
        "allowed-tools": ["Bash(git status:*, git diff:*)", "Bash"]
    }


def test_a_hash_inside_a_quoted_flow_item_is_not_a_comment():
    assert _fields("allowed-tools: [Read, 'Bash(echo #1)'] # tools") == {
        "allowed-tools": ["Read", "Bash(echo #1)"]
    }


def test_an_unquoted_flow_list_still_splits_at_commas():
    assert _fields("allowed-tools: [Read, Write]") == {"allowed-tools": ["Read", "Write"]}


@pytest.mark.parametrize(
    "lines",
    [
        ("allowed-tools:", "- Read", "- Bash"),
        ("allowed-tools:", "  - Read", "  - Bash"),
        ("allowed-tools:", "  # Available tools", "  - Read", "  - Bash"),
        ("allowed-tools: # tools", "  - Read", "  - Bash"),
        ("allowed-tools:", "# Available tools", "- Read", "", "- Bash"),
    ],
)
def test_a_block_list_is_read_at_any_indent_and_around_comments(lines):
    assert _fields(*lines, "name: weather") == {
        "allowed-tools": ["Read", "Bash"],
        "name": "weather",
    }


def test_a_column_zero_list_ends_at_the_next_key():
    frontmatter = parse_frontmatter("---\nallowed-tools:\n- Read\n# end\nname: weather\n---\n")

    assert frontmatter.lines == {"allowed-tools": (2, 3), "name": (5, 5)}


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("|", "one\ntwo\n"),
        ("|-", "one\ntwo"),
        ("|+", "one\ntwo\n\n"),
        (">", "one two\n"),
        (">-", "one two"),
    ],
)
def test_a_block_scalar_keeps_its_chomping(header, expected):
    assert _fields(f"description: {header}", "  one", "  two", "", "name: x") == {
        "description": expected,
        "name": "x",
    }


@pytest.mark.parametrize("style", ["|", ">"])
def test_a_block_scalar_preserves_spaces_beyond_its_explicit_indent(style):
    assert _fields(f"description: {style}2", "  text")["description"] == "text\n"
    assert _fields(f"description: {style}2", "    text")["description"] == "  text\n"
    assert _fields(f"description: {style}", "    text")["description"] == "text\n"


@pytest.mark.parametrize("style", ["|", ">"])
def test_a_block_scalar_keeps_trailing_spaces(style):
    assert _fields(f"description: {style}-", "  one  ", "  two  ")["description"] == (
        "one  \ntwo  " if style == "|" else "one   two  "
    )


def test_a_literal_block_keeps_spaces_on_a_whitespace_only_line():
    # Two spaces are the indentation; the other three are text.
    assert _fields("description: |-", "  a", "     ", "  b")["description"] == "a\n   \nb"
    # A line no longer than the indentation is just empty.
    assert _fields("description: |-", "    a", " ", "    b")["description"] == "a\n\nb"


def test_a_literal_block_keeps_spaces_on_a_trailing_whitespace_only_line():
    assert _fields("description: |-", "  a", "   ")["description"] == "a\n "
    assert _fields("description: |+", "  a", "    ", "")["description"] == "a\n  \n\n"


@pytest.mark.parametrize(
    ("lines", "expected"),
    [
        # Each blank line between two ordinary lines is one line feed.
        (["  a", "  b", "", "  c", "", "", "  d"], "a b\nc\n\nd"),
        # Blank lines before the first line are line feeds too.
        (["", "  a", "  b"], "\na b"),
        # Lines next to a more indented line keep their line breaks.
        (["  a", "  b", "    c", "    d", "  e"], "a b\n  c\n  d\ne"),
        (["  a", "", "    c", "", "  e"], "a\n\n  c\n\ne"),
        # A whitespace-only line past the indentation is more indented text.
        (["  a", "    ", "  b"], "a\n  \nb"),
        (["  a", "   ", "  b"], "a\n \nb"),
        # A tab starts a more indented line as well.
        (["  a", "  \tb", "  c"], "a\n\tb\nc"),
    ],
)
def test_a_folded_block_follows_yaml_folding(lines, expected):
    # Expected values were read from a YAML parser.
    assert _fields("description: >-", *lines)["description"] == expected


def test_a_plain_scalar_may_start_on_the_line_below_its_key():
    assert _fields("description:", "  Gets the weather", "  for a city. # note") == {
        "description": "Gets the weather for a city."
    }


def test_a_quoted_scalar_may_start_on_the_line_below_its_key():
    assert _fields("description:", '  "Gets # the weather."') == {
        "description": "Gets # the weather."
    }


def test_a_nested_mapping_is_still_none():
    assert _fields("metadata:", "  version: 1") == {"metadata": None}


def test_a_trailing_comment_is_not_part_of_a_plain_value():
    frontmatter = parse_frontmatter("---\ndescription: Weather.\n  # a note\nname: x\n---\n")

    assert frontmatter.fields["description"] == "Weather."
    assert frontmatter.lines["description"] == (2, 2)


@pytest.mark.parametrize("header", ["|", ">", "|-", ">+"])
def test_a_block_holding_only_spaces_sets_no_indentation_and_reads_as_empty(header):
    # No line has text, so none sets an indentation: they are all blank lines.
    value = _fields(f"description: {header}", " " * 1025, "name: x")["description"]
    assert value == ("\n" if header.endswith("+") else "")


@pytest.mark.parametrize("header", ["|2", ">2+"])
def test_an_explicit_indent_block_keeps_a_line_of_only_spaces_past_the_indent(header):
    value = _fields(f"description: {header}", " " * 1026, "name: x")["description"]
    # 1,024 spaces past the indent, then the final line break.
    assert value == " " * 1024 + "\n"


def test_a_no_break_space_is_text_in_a_block_scalar():
    # Only a space or a tab is blank: the no-break space sets the indentation and is kept.
    assert _fields("description: >", "   ", "    text")["description"] == " \n  text\n"
    assert _fields("description: |-", "   ")["description"] == " "


def test_a_tab_does_not_indent_a_block_scalar():
    assert _fields("description: |-", "  \tc")["description"] == "\tc"


def test_a_line_holding_only_a_tab_sets_the_indentation_of_a_block_scalar():
    # The two spaces indent the first line; the tab is its text. The next line is more indented.
    value = _fields("description: >-", "  \t", "    text", "name: x")["description"]
    assert value == "\t\n  text"
    long_value = _fields("description: >-", "  \t", "    " + "x" * 1024)["description"]
    assert long_value == "\t\n  " + "x" * 1024


def test_a_comment_less_indented_than_a_block_scalar_ends_it():
    fields = _fields("description: >-", "    " + "x" * 1024, "  # comment", "name: y")
    assert fields["description"] == "x" * 1024
    assert fields["name"] == "y"


def test_a_comment_as_indented_as_a_block_scalar_is_text():
    value = _fields("description: |-", "  a", "  # b", "name: y")["description"]
    assert value == "a\n# b"


def test_a_lone_carriage_return_inside_a_folded_block_scalar_is_a_line_break():
    assert _fields("description: >-", "  a\r\r  b", "name: x") == {
        "description": "a\nb",
        "name": "x",
    }


def test_a_lone_carriage_return_inside_a_literal_block_scalar_is_a_line_break():
    assert _fields("description: |-", "  a\r\r  b", "name: x") == {
        "description": "a\n\nb",
        "name": "x",
    }
    assert _fields("description: |", "  a\r  b", "name: x")["description"] == "a\nb\n"


def test_repeated_trailing_carriage_returns_in_a_block_scalar_are_line_breaks():
    # CRLF is one break; the extra CR before it is a break of its own, as in YAML.
    text = "---\ndescription: |\n  " + "x" * 1021 + "\r\r\n  y\n---\n"
    value = parse_frontmatter(text).fields["description"]
    assert value == "x" * 1021 + "\n\ny\n"
    assert len(value) == 1025


def test_three_trailing_carriage_returns_in_a_block_scalar_are_three_line_breaks():
    assert _fields("description: |-", "  a\r\r\r", "  b", "name: x") == {
        "description": "a\n\n\nb",
        "name": "x",
    }
    assert _fields("description: >-", "  a\r\r\r", "  b")["description"] == "a\n\nb"


def test_repeated_trailing_carriage_returns_leave_plain_and_quoted_values_clean():
    for value in ("abc", '"abc"', "'abc'"):
        assert _fields(f"description: {value}\r\r\r")["description"] == "abc"


def test_block_scalar_spans_stay_in_physical_lines_with_lone_carriage_returns():
    text = "---\ndescription: |-\n  " + "x" * 1025 + "\r" * 4 + "  y\n---\n"
    assert parse_frontmatter(text).lines["description"] == (2, 3)


def test_block_scalar_span_with_a_lone_carriage_return_excludes_the_next_field():
    parsed = parse_frontmatter("---\ndescription: |-\n  a\r  b\nname: x\n---\n")
    assert parsed.lines["description"] == (2, 3)
    assert parsed.lines["name"] == (4, 4)


def test_extra_carriage_returns_after_a_key_do_not_hide_its_list():
    text = "---\nallowed-tools:\r\r\n  - Bash\n---\n"
    assert parse_frontmatter(text).fields == {"allowed-tools": ["Bash"]}


def test_extra_carriage_returns_inside_a_quoted_scalar_are_line_breaks():
    # CR CRLF is two breaks, which YAML folds to one line feed; never a literal CR.
    for quote in ('"', "'"):
        text = f"---\ndescription: {quote}a\r\r\n  b{quote}\n---\n"
        assert parse_frontmatter(text).fields["description"] == "a\nb"
    three = '---\ndescription: "a\r\r\r\n  b"\n---\n'
    assert parse_frontmatter(three).fields["description"] == "a\n\nb"
    later = '---\ndescription: "a\r\n  b\r\r\n  c"\n---\n'
    assert parse_frontmatter(later).fields["description"] == "a b\nc"


def test_quoted_and_plain_multiline_values_fold_with_plain_crlf():
    assert _fields('description: "a\r', '  b"')["description"] == "a b"
    assert _fields("description: a\r", "  b")["description"] == "a b"


def test_extra_carriage_returns_after_a_block_header_are_leading_blank_lines():
    cases = {"|": "\nxy\n", "|-": "\nxy", "|+": "\nxy\n", ">": "\nxy\n", ">-": "\nxy"}
    for style, expected in cases.items():
        text = f"---\ndescription: {style}\r\r\n  xy\n---\n"
        assert parse_frontmatter(text).fields["description"] == expected
    text = "---\ndescription: |\r\r\n  " + "x" * 1023 + "\n---\nname: after\n"
    assert len(parse_frontmatter(text).fields["description"]) == 1025


def test_empty_list_items_ending_in_extra_carriage_returns_keep_the_list():
    # An empty item is dropped, as for a plain "-"; the items around it stay.
    text = "---\nallowed-tools:\r\r\n- Read\n-\r\r\n- Write\n---\n"
    assert parse_frontmatter(text).fields["allowed-tools"] == ["Read", "Write"]
    text = "---\nallowed-tools:\n  - Read\n  -\r\r\n  - Write\n---\n"
    assert parse_frontmatter(text).fields["allowed-tools"] == ["Read", "Write"]
    text = "---\nallowed-tools:\n  - Read\r\r\n  - Write\n---\n"
    assert parse_frontmatter(text).fields["allowed-tools"] == ["Read", "Write"]


def test_a_lone_carriage_return_inside_a_quoted_scalar_is_a_line_break():
    # YAML reads "a", a blank line of spaces, a blank line and "b" as a, LF, LF, b.
    text = '---\ndescription: "a\r \r\r\n  b"\n---\n'
    assert parse_frontmatter(text).fields["description"] == "a\n\nb"
    text = "---\ndescription: 'a\rb'\n---\n"
    assert parse_frontmatter(text).fields["description"] == "a b"


def test_block_header_carriage_returns_leave_the_next_field_on_its_own_line():
    text = "---\ndescription: |\r\r\n  xy\nname: x\n---\n"
    parsed = parse_frontmatter(text)
    assert parsed.fields == {"description": "\nxy\n", "name": "x"}
    assert parsed.lines["description"] == (2, 3)
    assert parsed.lines["name"] == (4, 4)
