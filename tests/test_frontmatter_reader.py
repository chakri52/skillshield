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


# The expected values below were checked against PyYAML's safe_load; the tests state them
# outright so they do not depend on PyYAML being installed.


def _wrap(body, break_="\n"):
    return f"---{break_}{body}---{break_}"


def test_a_flow_list_that_closes_on_a_continuation_line_is_read():
    text = "---\nallowed-tools: [Bash,\n  Read]\nname: x\n---\n"
    parsed = parse_frontmatter(text)
    assert parsed.fields == {"allowed-tools": ["Bash", "Read"], "name": "x"}
    assert parsed.lines["allowed-tools"] == (2, 3)
    assert parsed.lines["name"] == (4, 4)


def test_a_flow_list_over_several_lines_keeps_quotes_and_comments_straight():
    text = "---\nallowed-tools: [Bash, # first\n  'Bash(a, b)', # c, d\n  \"R#x\"] # end\n---\n"
    assert parse_frontmatter(text).fields == {"allowed-tools": ["Bash", "Bash(a, b)", "R#x"]}


def test_a_flow_list_that_never_closes_stays_unread():
    # Guard: the old code gave the same answer.
    assert _fields("allowed-tools: [Bash,", "  Read", "name: x") == {
        "allowed-tools": None,
        "name": "x",
    }


def test_an_unclosed_flow_list_takes_comments_and_indented_lines_but_not_the_next_key():
    text = "---\nallowed-tools: [Bash,\n# c\n  Read\nname: x\n---\n"
    parsed = parse_frontmatter(text)
    assert parsed.fields == {"allowed-tools": None, "name": "x"}
    assert parsed.lines["allowed-tools"] == (2, 4)
    assert parsed.lines["name"] == (5, 5)


_BASH_READ = {"allowed-tools": ["Read", "Bash"], "name": "x"}


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ("allowed-tools: [Read,\n  Bash\n]\nname: x\n", _BASH_READ),
        ("allowed-tools: [Read,\n# comment\n  Bash]\nname: x\n", _BASH_READ),
        ("allowed-tools: [Read,\n  # a\n# b\n  Bash\n  ]\nname: x\n", _BASH_READ),
        # Guard: a plain CRLF list parses the same with or without the carriage-return changes.
        ("allowed-tools: [Read,\r\n  Bash\r\n]\r\nname: x\r\n", _BASH_READ),
        # A continuation line with no indentation that closes the list.
        ("allowed-tools: [Read,\nBash]\nname: x\n", _BASH_READ),
        ("allowed-tools: [Read,\nBash] # c\nname: x\n", _BASH_READ),
        (
            'allowed-tools: ["Ba\\\n   sh", Read]\nname: x\n',
            {"allowed-tools": ["Bash", "Read"], "name": "x"},
        ),
        (
            "allowed-tools: ['Ba\n   sh', Read]\nname: x\n",
            {"allowed-tools": ["Ba sh", "Read"], "name": "x"},
        ),
        (
            "allowed-tools: [\"a\\\n   b\\\n   c\", 'x\n\n y']\nname: x\n",
            {"allowed-tools": ["abc", "x\ny"], "name": "x"},
        ),
        # A quoted item whose continuation line looks like a comment: it is text.
        ('allowed-tools: [Bash, "a\n  #b"]\n', {"allowed-tools": ["Bash", "a #b"]}),
        ('allowed-tools:\n  [Bash, "a\n  #b"]\n', {"allowed-tools": ["Bash", "a #b"]}),
        (
            'allowed-tools: [Bash, "a\n  # b ]"]\nname: x\n',
            {"allowed-tools": ["Bash", "a # b ]"], "name": "x"},
        ),
        # Spaces and carriage returns at the end of a line inside quotes are not dropped.
        ('allowed-tools: ["Ba\\ \n  sh"]\n', {"allowed-tools": ["Ba  sh"]}),
        ('allowed-tools: ["Ba\\ \r\r\n  sh"]\n', {"allowed-tools": ["Ba \nsh"]}),
    ],
)
def test_flow_lists_over_several_lines_read_as_yaml_does(body, expected):
    assert parse_frontmatter(_wrap(body)).fields == expected


def test_an_unindented_line_that_does_not_close_the_list_is_not_taken():
    text = "---\nallowed-tools: [Read,\nname: x\n---\n"
    parsed = parse_frontmatter(text)
    assert parsed.fields == {"allowed-tools": None, "name": "x"}
    assert parsed.lines["name"] == (3, 3)


def test_an_unindented_line_closing_the_list_keeps_the_next_key_apart():
    text = "---\nallowed-tools: [Read,\nBash]\nname: x\n---\n"
    parsed = parse_frontmatter(text)
    assert parsed.lines["allowed-tools"] == (2, 3)
    assert parsed.lines["name"] == (4, 4)


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        (
            'description: "a\r  b"\rallowed-tools: Read\r',
            {"description": "a b", "allowed-tools": "Read"},
        ),
        (
            "description: 'a\r  b'\rallowed-tools: Read\r",
            {"description": "a b", "allowed-tools": "Read"},
        ),
        ("allowed-tools: [Read,\r Bash]\rname: x\r", _BASH_READ),
        ("allowed-tools: [Read,\rBash]\rname: x\r", _BASH_READ),
        ('allowed-tools: ["a\r b"]\rname: x\r', {"allowed-tools": ["a b"], "name": "x"}),
    ],
)
def test_a_carriage_return_only_scalar_ends_where_it_closes(body, expected):
    assert parse_frontmatter(_wrap(body, "\r")).fields == expected


def test_an_escaped_line_break_in_a_double_quoted_item_joins_the_lines():
    text = "---\nallowed-tools: [\"Ba\\\n   sh\", 'Re\n   ad']\n---\n"
    assert parse_frontmatter(text).fields == {"allowed-tools": ["Bash", "Re ad"]}


def test_a_file_framed_with_carriage_returns_alone_is_read():
    text = "---\rallowed-tools: Bash\rname: x\r---\r"
    assert parse_frontmatter(text).fields == {"allowed-tools": "Bash", "name": "x"}


def test_carriage_return_only_body_lines_keep_block_scalars_and_lists():
    text = "---\rdescription: |\r  a\r  b\rtools: [Read, Write]\r---\r"
    assert parse_frontmatter(text).fields == {
        "description": "a\nb\n",
        "tools": ["Read", "Write"],
    }


def test_carriage_return_only_framing_keeps_physical_line_spans():
    text = "---\nname: x\ndescription: a\rb\nafter: y\n---\n"
    parsed = parse_frontmatter(text)
    assert parsed.fields["description"] == "a"
    assert parsed.lines["after"] == (4, 4)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("---\ndescription: xxx\r\r\r\n  y\n---\n", "xxx\n\ny"),
        ("---\ndescription: a\n\n\n  b\n  c\n---\n", "a\n\nb c"),
        ("---\ndescription:\r\r\r\n  x\r\r\n  y\n---\n", "x\ny"),
        ("---\ndescription: a\r\r\n  b # c\n---\n", "a\nb"),
        # Guard: a plain CRLF line passes without the carriage-return changes too.
        ("---\ndescription: a\r\n  b\n---\n", "a b"),
    ],
)
def test_plain_scalar_line_breaks_fold_as_yaml_does(text, expected):
    assert parse_frontmatter(text).fields == {"description": expected}


def test_repeated_line_breaks_in_a_plain_description_are_kept():
    text = "---\ndescription: " + "x" * 1022 + "\r\r\r\n  y\n---\n"
    assert len(parse_frontmatter(text).fields["description"]) == 1025
    text = "---\ndescription:\n  " + "x" * 1022 + "\r\r\r\n  y\n---\n"
    assert len(parse_frontmatter(text).fields["description"]) == 1025


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # An unindented plain item on its own line, with the closing bracket after it.
        (
            "---\nallowed-tools: [Read, \nBash \n]\n---\n",
            {"allowed-tools": ["Read", "Bash"]},
        ),
        (
            "---\nallowed-tools: [Read,\nBash,\nGrep\n]\n---\n",
            {"allowed-tools": ["Read", "Bash", "Grep"]},
        ),
        # A key line is never a continuation: the next field survives an unclosed list.
        (
            "---\ndescription: [x, \nallowed-tools: [Bash]\n---\n",
            {"description": None, "allowed-tools": ["Bash"]},
        ),
        (
            "---\ndescription: [x, \nname: y\n---\n",
            {"description": None, "name": "y"},
        ),
        # Even a line that would close the list is a field, not a continuation.
        (
            "---\ndescription: [x,\nname: y]\nallowed-tools: Bash\n---\n",
            {"description": None, "name": "y]", "allowed-tools": "Bash"},
        ),
    ],
)
def test_unindented_flow_items_are_read_but_a_key_line_is_never_one(text, expected):
    assert parse_frontmatter(text).fields == expected


def test_an_unclosed_list_keeps_the_next_field_and_the_spans():
    parsed = parse_frontmatter("---\ndescription: [x, \nallowed-tools: [Bash]\n---\n")
    assert parsed.lines["description"] == (2, 2)
    assert parsed.lines["allowed-tools"] == (3, 3)


def test_a_cr_split_key_line_ends_an_open_flow_list():
    parsed = parse_frontmatter("---\ndescription: [x,\rallowed-tools: [Bash]\r---\n")
    assert parsed.fields["description"] is None  # the list never closes, as with line feeds
    assert parsed.fields["allowed-tools"] == ["Bash"]


def test_a_cr_inside_a_quoted_flow_item_stays_in_the_list():
    parsed = parse_frontmatter('---\ndescription: ["a\rb", c]\n---\n')
    assert parsed.fields["description"] == ["a b", "c"]
    parsed = parse_frontmatter("---\ndescription: ['a\rb\n---\n")
    assert "description" in parsed.fields


def test_a_key_looking_line_inside_a_quoted_flow_item_is_text():
    parsed = parse_frontmatter('---\nallowed-tools: [Bash, "a\nname: b"]\n---\n')
    assert parsed.fields == {"allowed-tools": ["Bash", "a name: b"]}


def test_a_key_line_after_a_closed_quote_in_an_open_list_is_a_field():
    parsed = parse_frontmatter('---\ndescription: ["a", \nname: b\n---\n')
    assert parsed.fields["name"] == "b"


def test_an_unclosed_quote_in_a_flow_list_does_not_swallow_the_next_field():
    parsed = parse_frontmatter('---\ndescription: ["oops,\nallowed-tools: [Bash]\n---\n')
    assert parsed.fields["allowed-tools"] == ["Bash"]
    assert parsed.fields["description"] is None


def test_a_key_looking_line_that_closes_its_quote_on_a_later_line_is_text():
    parsed = parse_frontmatter('---\nallowed-tools: [Bash, "a\nname: b\n  c"]\n---\n')
    assert parsed.fields == {"allowed-tools": ["Bash", "a name: b c"]}


def test_a_quote_closing_into_plain_text_does_not_hide_the_next_field():
    text = '---\ndescription: ["oops,\nallowed-tools: ["Bash"]\n---\n'
    parsed = parse_frontmatter(text)
    assert parsed.fields["allowed-tools"] == ["Bash"]
    assert parsed.fields["description"] is None


def test_a_key_looking_line_in_a_quoted_item_followed_by_a_comma_is_text():
    parsed = parse_frontmatter('---\nallowed-tools: [Bash, "a\nname: b", "c"]\n---\n')
    assert parsed.fields == {"allowed-tools": ["Bash", "a name: b", "c"]}


def test_a_clean_close_on_an_earlier_item_does_not_vouch_for_a_later_unclosed_quote():
    text = '---\ndescription: ["ok", "oops\nallowed-tools: [Bash]\n---\n'
    fields = parse_frontmatter(text).fields
    assert fields["description"] is None
    assert fields["allowed-tools"] == ["Bash"]


def test_an_unclosed_cr_split_quote_does_not_swallow_the_next_field():
    fields = parse_frontmatter('---\ndescription: "oops\rallowed-tools: Bash\n---\n').fields
    assert fields["description"] is None
    assert fields["allowed-tools"] == "Bash"


def test_a_cr_split_quote_that_closes_on_the_same_physical_line_stays_one_value():
    fields = parse_frontmatter('---\ndescription: "a\r  b"\rallowed-tools: Bash\n---\n').fields
    assert fields["description"] == "a b"
    assert fields["allowed-tools"] == "Bash"
    fields = parse_frontmatter('---\ndescription: "a\rb"\nallowed-tools: Bash\n---\n').fields
    assert fields["description"] == "a b"


# ── Round: block-list quoted continuations, flow list below a key, CR-only lines, NBSP ──


@pytest.mark.parametrize("quote", ['"', "'"])
def test_a_quoted_block_list_item_continued_on_an_indented_line_stays_one_item(quote):
    # PyYAML reads ['Bash', 'Read more'].
    lines = ["allowed-tools:", f"  - {quote}Bash{quote}", f"  - {quote}Read", f"    more{quote}"]
    assert _fields(*lines, "name: x") == {"allowed-tools": ["Bash", "Read more"], "name": "x"}


def test_a_block_list_with_a_continued_item_keeps_comments_and_empty_items():
    fields = _fields(
        "allowed-tools:", '- "Read', '  more"  # c', "# note", "-", "- Bash", "name: x"
    )
    assert fields == {"allowed-tools": ["Read more", "Bash"], "name": "x"}


def test_a_block_list_item_with_an_unclosed_quote_still_drops_only_that_item():
    # Guard: passes before and after the change.
    assert _fields("allowed-tools:", '  - "oops', "  - Bash") == {"allowed-tools": ["Bash"]}


def test_an_unclosed_flow_list_does_not_take_a_key_line_whose_value_fakes_a_quote_close():
    parsed = parse_frontmatter('---\ndescription: ["\nallowed-tools: [Bash]\nname: "# note"\n---\n')
    assert parsed.fields["allowed-tools"] == ["Bash"]
    assert parsed.fields["name"] == "# note"
    assert parsed.fields["description"] is None


# Guard: passes before and after the change.
def test_a_key_looking_line_in_a_quoted_item_is_text_when_the_list_closes_later():
    text = '---\nallowed-tools: [Bash, "a\nname: b", "c"\n  , d]\nname: z\n---\n'
    fields = parse_frontmatter(text).fields
    assert fields == {"allowed-tools": ["Bash", "a name: b", "c", "d"], "name": "z"}


def test_a_flow_list_opened_below_its_key_takes_an_unindented_closing_line():
    # PyYAML reads ['Read', 'Bash'].
    assert _fields("allowed-tools:", "  [Read,", "Bash]", "name: x") == {
        "allowed-tools": ["Read", "Bash"],
        "name": "x",
    }


# Guard: passes before and after the change.
def test_an_unclosed_flow_list_opened_below_its_key_does_not_swallow_the_next_field():
    fields = _fields("allowed-tools:", "  [Read,", "name: x")
    assert fields["name"] == "x"
    assert fields["allowed-tools"] is None


def test_a_carriage_return_only_file_numbers_every_field_line():
    text = "---\rname: x\rdescription: y\rallowed-tools: Bash\r---\r"
    assert parse_frontmatter(text).lines == {
        "name": (2, 2),
        "description": (3, 3),
        "allowed-tools": (4, 4),
    }


def test_trailing_no_break_space_is_part_of_a_plain_scalar():
    # PyYAML keeps U+00A0 as content: separation whitespace is only space and tab.
    value = parse_frontmatter("---\ndescription: xx\u00a0\n---\n").fields["description"]
    assert value == "xx\u00a0"
    value = parse_frontmatter("---\ndescription: " + "x" * 1024 + "\u00a0 \t\n---\n")
    assert value.fields["description"] == "x" * 1024 + "\u00a0"


def test_a_no_break_space_ending_a_continuation_line_is_kept():
    text = "---\ndescription: " + "x" * 1022 + "\n  y\u00a0\n---\n"
    value = parse_frontmatter(text).fields["description"]
    assert value == "x" * 1022 + " y\u00a0"
    assert len(value) == 1025


def test_a_line_holding_only_a_no_break_space_is_content():
    value = parse_frontmatter("---\ndescription: a\n  \u00a0\n---\n").fields["description"]
    assert value == "a \u00a0"


# ── Round: block-list continuations at the dash indentation and across blank lines ──


@pytest.mark.parametrize("quote", ['"', "'"])
def test_a_quoted_block_list_item_continued_at_the_dash_indentation_stays_one_item(quote):
    # PyYAML reads ['Bash', 'Read more'].
    lines = ["allowed-tools:", f"  - {quote}Bash{quote}", f"  - {quote}Read", f"  more{quote}"]
    assert _fields(*lines, "name: x") == {"allowed-tools": ["Bash", "Read more"], "name": "x"}


@pytest.mark.parametrize("quote", ['"', "'"])
def test_a_blank_line_inside_a_quoted_block_list_item_is_a_line_feed(quote):
    # PyYAML reads ['Bash', 'Read\nmore'].
    lines = [
        "allowed-tools:",
        f"  - {quote}Bash{quote}",
        f"  - {quote}Read",
        "",
        f"    more{quote}",
    ]
    assert _fields(*lines, "name: x") == {"allowed-tools": ["Bash", "Read\nmore"], "name": "x"}


def test_a_list_item_at_the_dash_indentation_ends_an_open_quote_as_before():
    # Guard: passes before and after the change.
    assert _fields("allowed-tools:", '  - "Bash"', '  - "oops', '  - "Read"') == {
        "allowed-tools": ["Bash", "Read"]
    }


# ── Round 3 ──


def test_a_bracket_of_a_later_field_does_not_close_an_unclosed_list():
    assert _fields(
        'description: ["', "allowed-tools: [Bash]", 'name: "# note"', "other: [Read]"
    ) == {
        "description": None,
        "allowed-tools": ["Bash"],
        "name": "# note",
        "other": ["Read"],
    }


def test_a_list_still_closes_on_a_continuation_line_after_a_key_looking_line():
    # Guard: inside an open quote a key-looking line is text.
    fields = _fields('allowed-tools: [Bash, "a', "name: b", '  c"]')
    assert fields["allowed-tools"] == ["Bash", "a name: b c"]


def test_an_unclosed_block_item_keeps_its_neighbours():
    assert _fields("allowed-tools:", '  - "Read', '    more"', '  - "oops', "  - Bash") == {
        "allowed-tools": ["Read more", "Bash"]
    }


def test_an_unclosed_last_block_item_keeps_the_complete_ones_before_it():
    assert _fields("allowed-tools:", '  - "Bash"', '  - "Read', '    more"', '  - "oops') == {
        "allowed-tools": ["Bash", "Read more"]
    }


def test_a_lone_unclosed_block_item_is_still_not_a_list():
    # Guard: passes before and after the change (nothing complete precedes it).
    assert _fields("allowed-tools:", '  - "oops') == {"allowed-tools": []}


def test_a_closing_bracket_followed_by_junk_does_not_close_the_list_for_the_look_ahead():
    text = '---\ndescription: ["\nallowed-tools: [Bash]\nname: "# note"\n  ] junk\n---\n'
    assert parse_frontmatter(text).fields["allowed-tools"] == ["Bash"]


# Guard: passes before and after the change (a ] and a comment is a real close).
def test_a_closing_bracket_followed_by_a_comment_still_closes_the_list():
    text = '---\ndescription: ["\nallowed-tools: [Bash]\nname: "# note"\n  ] # c\n---\n'
    assert parse_frontmatter(text).fields == {"description": [" allowed-tools: [Bash] name: "]}


# Guard: passes before and after the change; it keeps the look-ahead linear.
def test_many_fake_closes_each_followed_by_a_field_stay_fast():
    import time

    lines = ['description: ["']
    for i in range(3000):
        lines += [f'k{i}: "# x"', f"o{i}: [Read]"]
    start = time.perf_counter()
    _fields(*lines)
    assert time.perf_counter() - start < 2


# Expected values below were checked against PyYAML.
def test_a_dash_line_inside_a_quote_that_closes_later_is_not_a_new_item():
    assert _fields("allowed-tools:", '  - "Bash(git status:*', "  - Bash", '  - )"') == {
        "allowed-tools": ["Bash(git status:* - Bash - )"]
    }


def test_a_dash_line_after_a_quote_that_never_closes_still_starts_the_next_item():
    # Guard: the unclosed item drops, its neighbours stay.
    assert _fields("allowed-tools:", '  - "Bash(git', "  - Read") == {"allowed-tools": ["Read"]}


def test_a_quoted_block_item_below_its_key_continues_over_an_escaped_line_break():
    text = '---\nallowed-tools:\n- "Ba\\\nsh"\n---\n'
    assert parse_frontmatter(text).fields == {"allowed-tools": ["Bash"]}


def test_a_quoted_block_item_below_its_key_still_lets_the_next_field_survive():
    # Guard: a quote that never closes must not swallow the field after it.
    fields = _fields("allowed-tools:", '- "Read', "name: demo")
    assert fields["name"] == "demo"


def test_a_comment_looking_line_inside_a_quoted_block_item_is_text():
    assert _fields("allowed-tools:", '  - "Read', '    # note"') == {
        "allowed-tools": ["Read # note"]
    }


def test_a_real_comment_between_block_items_is_still_skipped():
    assert _fields("allowed-tools:", "  - Read", "  # note", "  - Grep") == {
        "allowed-tools": ["Read", "Grep"]
    }


# Guard: passes before and after the change; the quote look-ahead in a block list stays linear.
def test_many_dash_lines_after_unclosed_quotes_stay_fast():
    import time

    lines = ["allowed-tools:"] + ['  - "Bash', "  - Read"] * 5000
    start = time.perf_counter()
    _fields(*lines)
    assert time.perf_counter() - start < 2


def test_a_block_item_quote_that_closes_later_takes_the_field_lines_as_text():
    # PyYAML folds the whole thing into one item, field-looking lines included.
    assert _fields(
        "allowed-tools:", '  - "Read', "  - Bash", "name: demo", "description: |", '  end"'
    ) == {"allowed-tools": ["Read - Bash name: demo description: | end"]}


def test_a_block_item_quote_that_never_closes_keeps_neighbours_and_later_fields():
    assert _fields("allowed-tools:", '  - "Read', "  - Bash", "name: demo") == {
        "allowed-tools": ["Bash"],
        "name": "demo",
    }


def test_a_quoted_item_after_an_unclosed_one_is_a_neighbour_and_may_continue():
    assert _fields("allowed-tools:", '- "Read', '- "Ba\\', 'sh"') == {"allowed-tools": ["Bash"]}


def test_a_quoted_item_after_an_unclosed_one_stays_a_neighbour():
    assert _fields("allowed-tools:", '- "oops', '- "Read"') == {"allowed-tools": ["Read"]}


@pytest.mark.parametrize(
    ("lines", "expected"),
    [
        (['description: "a', '  b"'], "a b"),
        (['description: "a\\', '  b"'], "ab"),
        (["description: 'a", "", "  b'"], "a\nb"),
        (["description:", '  "a\\ ', '  b"'], "a  b"),
    ],
)
def test_a_quoted_scalar_folds_its_line_breaks_as_yaml_does(lines, expected):
    assert _fields(*lines)["description"] == expected


@pytest.mark.parametrize(
    "lines",
    [
        ("description:", '  "Weather', '  # note"', "name: x"),
        ("description:", "  'Weather", "  # note'", "name: x"),
        ("description:", "", '  "Weather', '  # note"', "name: x"),
        ("description:", "  # first", '  "Weather', '  # note"', "name: x"),
        ('description: "Weather', '  # note"', "name: x"),
        ("description:", '  "Weather # note"', "name: x"),
    ],
)
def test_a_hash_line_inside_a_quoted_scalar_is_text_even_below_the_key(lines):
    assert _fields(*lines) == {"description": "Weather # note", "name": "x"}


def test_a_comment_after_a_quoted_scalar_below_its_key_is_not_part_of_it():
    fm = parse_frontmatter('---\ndescription:\n  "Weather"\n  # real comment\nname: x\n---\n')
    assert fm.fields == {"description": "Weather", "name": "x"}
    assert fm.lines["description"] == (2, 3)


def test_a_hash_continuation_that_closes_the_quote_is_text_but_a_later_comment_is_not():
    fm = parse_frontmatter(
        '---\ndescription:\n  "Weather\n  # note"\n  # real comment\nname: x\n---\n'
    )
    assert fm.fields == {"description": "Weather # note", "name": "x"}
    assert fm.lines["description"] == (2, 4)


def test_many_trailing_comments_after_a_quoted_scalar_below_its_key():
    comments = "  # note\n" * 2000
    fm = parse_frontmatter(f'---\ndescription:\n  "Weather"\n{comments}name: x\n---\n')
    assert fm.fields == {"description": "Weather", "name": "x"}
    assert fm.lines["description"] == (2, 3)


def test_read_declared_keeps_a_description_with_a_hash_continuation(tmp_path):
    from skillshield.lock import read_declared

    skill = tmp_path / "weather"
    skill.mkdir()
    (skill / "SKILL.md").write_text(
        '---\nname: x\ndescription:\n  "Weather\n  # note"\n---\n', encoding="utf-8"
    )
    assert read_declared(skill)["description"] == "Weather # note"
