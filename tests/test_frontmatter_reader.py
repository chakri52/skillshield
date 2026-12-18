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


def test_a_plain_scalar_may_start_on_the_line_below_its_key():
    assert _fields("description:", "  Gets the weather", "  for a city. # note") == {
        "description": "Gets the weather for a city."
    }


def test_a_quoted_scalar_may_start_on_the_line_below_its_key():
    assert _fields("description:", '  "Gets # the weather."') == {
        "description": "Gets # the weather."
    }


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


def test_a_nested_mapping_is_still_none():
    assert _fields("metadata:", "  version: 1") == {"metadata": None}


def test_a_trailing_comment_is_not_part_of_a_plain_value():
    frontmatter = parse_frontmatter("---\ndescription: Weather.\n  # a note\nname: x\n---\n")

    assert frontmatter.fields["description"] == "Weather."
    assert frontmatter.lines["description"] == (2, 2)
