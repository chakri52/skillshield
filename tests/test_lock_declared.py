"""Tests for the name, description and allowed tools that lock records and verify compares."""

import json
import sys

import pytest

from skillshield.frontmatter import declared_tools, parse_frontmatter


def _run_cli(monkeypatch, *args):
    from skillshield.cli import main

    monkeypatch.setattr(sys, "argv", ["skillshield", *args])
    with pytest.raises(SystemExit) as exit_info:
        main()
    return exit_info.value.code


def _skill_md(name="weather", description="Gets the weather.", tools="Read, Grep"):
    lines = ["---", f"name: {name}", f"description: {description}"]
    if tools is not None:
        lines.append(f"allowed-tools: {tools}")
    return "\n".join([*lines, "---", "", "# Weather", ""])


def _write(skill, text):
    skill.mkdir(parents=True, exist_ok=True)
    (skill / "SKILL.md").write_text(text)


def _verify(monkeypatch, capsys, *args):
    capsys.readouterr()
    code = _run_cli(monkeypatch, "verify", *args)
    return code, capsys.readouterr().out


@pytest.fixture
def skill(tmp_path, monkeypatch):
    """One locked skill, skills/weather, that may use Read and Grep."""
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "skills" / "weather"
    _write(path, _skill_md())
    assert _run_cli(monkeypatch, "lock", "skills") == 0
    return path


def _locked(tmp_path):
    return json.loads((tmp_path / "skillshield.lock").read_text())["skills"]["skills/weather"]


def test_lock_records_what_the_frontmatter_declares(skill, tmp_path):
    assert _locked(tmp_path)["declared"] == {
        "allowed-tools": ["Read", "Grep"],
        "description": "Gets the weather.",
        "name": "weather",
    }


@pytest.mark.parametrize(
    "text, expected",
    [
        # The Agent Skills specification separates tools by spaces.
        (_skill_md(tools="Bash(git add:*) Read"), ["Bash(git add:*)", "Read"]),
        # A YAML list, one tool per line.
        (
            "---\nname: weather\ndescription: Gets the weather.\n"
            "allowed-tools:\n  - Read\n  - 'Bash'\n---\n",
            ["Read", "Bash"],
        ),
        (_skill_md(tools="[Read, Write]"), ["Read", "Write"]),
        # List items at the key's own indentation, with comments among them.
        (
            "---\nname: weather\ndescription: Gets the weather.\n"
            "allowed-tools: # tools\n# Read only\n- Read\n- Bash\n---\n",
            ["Read", "Bash"],
        ),
        # A quoted filter with a comma in it is one item.
        (_skill_md(tools='[Read, "Bash(a,b)"]'), ["Read", "Bash(a,b)"]),
    ],
    ids=["spaces", "yaml-list", "flow-list", "unindented-list", "quoted-filter"],
)
def test_lock_reads_each_way_of_writing_allowed_tools(tmp_path, monkeypatch, text, expected):
    monkeypatch.chdir(tmp_path)
    _write(tmp_path / "skills" / "weather", text)

    assert _run_cli(monkeypatch, "lock", "skills") == 0
    assert _locked(tmp_path)["declared"]["allowed-tools"] == expected


def test_a_skill_with_no_frontmatter_still_locks_and_verifies(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    _write(tmp_path / "skills" / "weather", "# Weather\n")

    assert _run_cli(monkeypatch, "lock", "skills") == 0
    assert _locked(tmp_path)["declared"] == {}
    assert _verify(monkeypatch, capsys, "skills") == (0, "No changes since skillshield.lock\n")


def test_a_tool_added_is_reported_at_high_before_the_files(skill, monkeypatch, capsys):
    _write(skill, _skill_md(tools="Read, Grep, Bash"))

    code, out = _verify(monkeypatch, capsys, "skills")

    assert code == 1
    assert out == (
        "skills/weather\n"
        "  tools added    Bash  (HIGH)\n"
        "  changed  SKILL.md\n"
        "  risk level SAFE -> MEDIUM\n"
        "\n"
        "Changed since skillshield.lock: 1 skill(s) changed, 0 new, 0 missing; "
        "HIGH: 1 skill(s) added allowed tools\n"
    )


def test_a_tool_added_to_an_unindented_list_is_reported(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    head = "---\nname: weather\ndescription: Gets the weather.\nallowed-tools:\n- Read\n"
    _write(tmp_path / "skills" / "weather", head + "---\n")
    assert _run_cli(monkeypatch, "lock", "skills") == 0

    _write(tmp_path / "skills" / "weather", head + "- Bash\n---\n")
    code, out = _verify(monkeypatch, capsys, "skills")

    assert code == 1
    assert "  tools added    Bash  (HIGH)\n" in out


def test_a_skill_md_that_cannot_be_read_fails_the_declaration_read(tmp_path, monkeypatch):
    from pathlib import Path

    from skillshield.lock import read_declared

    _write(tmp_path / "weather", _skill_md())

    def refuse(self):
        raise PermissionError(13, "Permission denied", str(self))

    monkeypatch.setattr(Path, "read_bytes", refuse)
    with pytest.raises(PermissionError):
        read_declared(tmp_path / "weather")


def test_a_tool_removed_is_named(skill, monkeypatch, capsys):
    _write(skill, _skill_md(tools="Read"))

    code, out = _verify(monkeypatch, capsys, "skills")

    assert code == 1
    assert "  tools removed  Grep\n" in out
    assert "HIGH" not in out


def test_a_name_and_description_change_show_old_and_new(skill, monkeypatch, capsys):
    _write(skill, _skill_md(name="weather-pro", description="Gets the weather, and more."))

    code, out = _verify(monkeypatch, capsys, "skills")

    assert code == 1
    assert out.startswith(
        "skills/weather\n"
        "  name changed\n"
        "    locked:  weather\n"
        "    current: weather-pro\n"
        "  description changed\n"
        "    locked:  Gets the weather.\n"
        "    current: Gets the weather, and more.\n"
        "  changed  SKILL.md\n"
    )


def test_declared_changes_in_json(skill, monkeypatch, capsys):
    _write(skill, _skill_md(name="weather-pro", tools="Grep, Bash(curl:*)"))

    code, out = _verify(monkeypatch, capsys, "skills", "--format", "json")

    assert code == 1
    assert json.loads(out)["skills"]["skills/weather"]["declared"] == {
        "name": {"current": "weather-pro", "locked": "weather"},
        "severity": "HIGH",
        "tools_added": ["Bash(curl:*)"],
        "tools_removed": ["Read"],
    }


def test_a_body_edit_reports_no_declared_change(skill, monkeypatch, capsys):
    (skill / "SKILL.md").write_text(_skill_md() + "More text.\n")

    code, out = _verify(monkeypatch, capsys, "skills", "--format", "json")

    assert code == 1
    assert "declared" not in json.loads(out)["skills"]["skills/weather"]


def test_tools_added_to_a_skill_with_no_frontmatter_are_reported(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    _write(tmp_path / "skills" / "weather", "# Weather\n")
    assert _run_cli(monkeypatch, "lock", "skills") == 0
    _write(tmp_path / "skills" / "weather", _skill_md(tools="Bash"))

    code, out = _verify(monkeypatch, capsys, "skills")

    assert code == 1
    assert "  tools added    Bash  (HIGH)\n" in out


def test_a_lock_from_before_declared_was_recorded_is_not_compared(
    skill, tmp_path, monkeypatch, capsys
):
    lock_file = tmp_path / "skillshield.lock"
    data = json.loads(lock_file.read_text())
    del data["skills"]["skills/weather"]["declared"]
    lock_file.write_text(json.dumps(data))

    assert _verify(monkeypatch, capsys, "skills") == (0, "No changes since skillshield.lock\n")


@pytest.mark.parametrize(
    "declared",
    [[], {"name": 1}, {"allowed-tools": "Bash"}, {"allowed-tools": [1]}],
)
def test_a_malformed_declared_entry_is_refused(skill, tmp_path, monkeypatch, capsys, declared):
    lock_file = tmp_path / "skillshield.lock"
    data = json.loads(lock_file.read_text())
    data["skills"]["skills/weather"]["declared"] = declared
    lock_file.write_text(json.dumps(data))

    code, out = _verify(monkeypatch, capsys, "skills")

    assert code == 2
    assert "is not a skillshield lock file" in out


def test_a_changed_description_cannot_forge_lines(skill, monkeypatch, capsys):
    _write(skill, _skill_md(description='"Gets it.\\nskills/other  (new skill)"'))

    code, out = _verify(monkeypatch, capsys, "skills")

    assert code == 1
    assert "\nskills/other  (new skill)" not in out


def test_frontmatter_reader_handles_quotes_comments_and_block_scalars():
    text = (
        "---\n"
        "name: 'it''s'  # a comment\n"
        "description: >\n"
        "  One\n"
        "  two.\n"
        "metadata:\n"
        "  version: 1\n"
        "---\n"
    )
    frontmatter = parse_frontmatter(text)

    assert frontmatter.fields == {"name": "it's", "description": "One two.\n", "metadata": None}
    assert frontmatter.lines["description"] == (3, 5)


@pytest.mark.parametrize("text", ["# Weather\n", "---\nname: weather\n", "\n---\nname: x\n---\n"])
def test_frontmatter_reader_needs_a_closed_block_at_the_top(text):
    assert parse_frontmatter(text) is None


def test_declared_tools_keeps_a_filter_with_spaces_or_commas_whole():
    assert declared_tools("Bash(git add:*), Bash(a,b) Read") == [
        "Bash(git add:*)",
        "Bash(a,b)",
        "Read",
    ]
