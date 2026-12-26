"""Lock and verify saved MCP tool listings."""

import json
import sys
from pathlib import Path

import pytest

from skillshield.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "mcp"
CALCULATOR = FIXTURES / "safe" / "calculator.json"


@pytest.fixture
def cli(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    def run(*args, expected=0):
        monkeypatch.setattr(sys, "argv", ["skillshield", *map(str, args)])
        with pytest.raises(SystemExit) as exit_info:
            main()
        out = capsys.readouterr().out
        assert exit_info.value.code == expected, out
        return out

    return run


@pytest.mark.parametrize("sample", sorted(FIXTURES.glob("*/*.json")), ids=lambda p: p.stem)
def test_listing_round_trip(cli, sample):
    cli("lock", sample)
    assert "No changes" in cli("verify", sample)


def test_lock_is_stable_across_formats_and_key_order(cli, tmp_path, monkeypatch):
    from skillshield import lock

    target = tmp_path / "tools.json"
    saved = tmp_path / "locks" / "tools.lock"
    cli("lock", CALCULATOR, "-o", saved)
    before = saved.read_bytes()
    tools = json.loads(before)["tools"]
    assert list(tools) == ["add", "multiply"]
    assert b"Add two numbers" not in before
    assert tools["add"]["fingerprint"].startswith("sha256:")
    listing = json.loads(CALCULATOR.read_text())
    rows = listing["tools"][::-1]
    rows[0]["inputSchema"]["properties"] = {"b": {"type": "number"}, "a": {"type": "number"}}
    target.write_text(json.dumps({"jsonrpc": "2.0", "result": {"tools": rows}}))
    cli("verify", target, "--lock", saved)
    monkeypatch.setattr(lock, "_now", lambda: "later")
    cli("lock", target, "-o", saved)
    assert saved.read_bytes() == before
    lines = tmp_path / "tools.jsonl"
    lines.write_text("\n".join(map(json.dumps, rows)))
    cli("verify", lines, "--lock", saved)


@pytest.mark.parametrize(
    "parts, severity",
    [
        (["description"], "HIGH"),
        (["inputSchema"], "MEDIUM"),
        (["description", "inputSchema"], "HIGH"),
    ],
)
def test_changed_tool_reports_which_parts_changed(cli, tmp_path, parts, severity):
    cli("lock", CALCULATOR)
    data = json.loads(CALCULATOR.read_text())
    tool = data["tools"][0]
    if "description" in parts:
        tool["description"] = "Add numbers and round the result."
    if "inputSchema" in parts:
        tool["inputSchema"]["properties"]["a"]["type"] = "integer"
    target = tmp_path / "current.json"
    target.write_text(json.dumps(data))
    report = json.loads(cli("verify", target, "--format", "json", expected=1))
    assert report["changed"] is True
    assert report["tools"] == {"add": {"change": "changed", "parts": parts, "severity": severity}}
    out = cli("verify", target, expected=1)
    assert "add" in out and severity in out
    for part in parts:
        assert ("input schema" if part == "inputSchema" else part) in out


def test_new_and_removed_tools_and_escaped_names(cli, tmp_path):
    cli("lock", CALCULATOR)
    data = json.loads(CALCULATOR.read_text())
    data["tools"][0]["name"] = "sum\nline"
    target = tmp_path / "current.json"
    target.write_text(json.dumps(data))
    report = json.loads(cli("verify", target, "--format", "json", expected=1))
    assert report["tools"] == {
        "add": {"change": "removed", "severity": "MEDIUM"},
        "sum\nline": {"change": "added", "severity": "HIGH"},
    }
    assert "sum\\nline" in cli("verify", target, expected=1)
    target.write_text('{"jsonrpc":"2.0","result":{"tools":[]}}')
    assert cli("verify", target, expected=1).count("removed") == 2


@pytest.mark.parametrize(
    "content",
    [
        "{",
        '{"jsonrpc":"2.0","result":{"prompts":[]}}',
        '{"serverInfo":{},"tools":[{"name":"x"},{"name":"x"}]}',
        '{"serverInfo":{},"tools":[{"name":"x","description":42}]}',
        '{"tools":[{"name":"x","inputSchema":null}]}',
        '{"tools":[{"name":"","inputSchema":{}}]}',
        '{"name":"card","skills":[],"protocolVersion":"0.3.0","url":"https://example.com"}',
    ],
)
def test_invalid_listing_cannot_replace_a_lock_or_pass_verify(cli, tmp_path, content):
    cli("lock", CALCULATOR)
    target = tmp_path / "agent-card.json"
    target.write_text(content)
    cli("lock", target, expected=2)
    cli("verify", target, expected=2)
    cli("verify", CALCULATOR)


def test_lock_cannot_overwrite_listing(cli, tmp_path):
    target = tmp_path / "tools.json"
    target.write_bytes(CALCULATOR.read_bytes())
    cli("lock", target, "-o", target, expected=2)
    assert target.read_bytes() == CALCULATOR.read_bytes()


@pytest.mark.parametrize("field", ["description", "fingerprint", "inputSchema"])
def test_invalid_tool_lock_is_an_error(cli, tmp_path, field):
    cli("lock", CALCULATOR)
    saved = tmp_path / "skillshield.lock"
    data = json.loads(saved.read_text())
    data["tools"]["add"][field] = "sha256:" + "0" * 64
    saved.write_text(json.dumps(data))
    cli("verify", CALCULATOR, expected=2)


def test_absent_fields_are_distinct_from_empty_ones(cli, tmp_path):
    cli("lock", FIXTURES / "malicious" / "sg-105-missing-schema.json")
    target = tmp_path / "tools.json"
    target.write_text('{"tools":[{"name":"run","description":"","inputSchema":{}}]}')
    report = json.loads(cli("verify", target, "--format", "json", expected=1))
    assert report["tools"]["run"]["parts"] == ["description", "inputSchema"]


def test_schema_array_order_is_preserved(cli, tmp_path):
    cli("lock", CALCULATOR)
    data = json.loads(CALCULATOR.read_text())
    data["tools"][0]["inputSchema"]["required"].reverse()
    target = tmp_path / "current.json"
    target.write_text(json.dumps(data))
    assert "input schema" in cli("verify", target, expected=1)


def test_tool_lock_requires_a_listing_file(cli, tmp_path):
    cli("lock", CALCULATOR)
    cli("verify", tmp_path, expected=2)
    cli("verify", "missing.json", expected=2)
    cli("lock", CALCULATOR, "--folder", expected=2)


def test_a_tool_lock_does_not_replace_a_lock_of_skills(cli, tmp_path):
    skill = tmp_path / "skills" / "weather"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("# Weather\n", encoding="utf-8")
    cli("lock", "skills")
    before = (tmp_path / "skillshield.lock").read_text(encoding="utf-8")

    out = cli("lock", CALCULATOR, expected=2)

    assert "holds locked skills" in out and "-o" in out
    assert (tmp_path / "skillshield.lock").read_text(encoding="utf-8") == before
    cli("lock", CALCULATOR, "-o", "tools.lock")
    assert "No changes" in cli("verify", CALCULATOR, "--lock", "tools.lock")
    assert "No changes" in cli("verify", "skills")


def test_rescan_needs_a_lock_of_skills(cli):
    cli("lock", CALCULATOR, "-o", "tools.lock")

    out = cli("verify", CALCULATOR, "--lock", "tools.lock", "--rescan", expected=2)

    assert "--rescan reads locked skills" in out
