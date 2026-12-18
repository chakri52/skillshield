"""Performance budget tests for all detection rules in ALL_RULES."""

import time

import pytest

from skillshield.frontmatter import parse_frontmatter
from skillshield.mcp import McpTool, ToolListing
from skillshield.rules import ALL_RULES, RULE_UNRESTRICTED_SHELL_TOOLS

HOSTILE_INPUTS = [
    ("100k_blank_lines", "\n" * 100_000),
    ("1mb_spaces", " " * (1024 * 1024)),
    ("1mb_repeated_word", "word " * (1024 * 1024 // 5)),
    ("500kb_no_spaces", "a" * (500 * 1024)),
]

BUDGET_SECONDS = 1.0

LISTING_RULES = [rule for rule in ALL_RULES if rule.listing_fn is not None]


@pytest.mark.parametrize("rule", ALL_RULES, ids=lambda r: r.id)
@pytest.mark.parametrize(
    "input_name,payload", HOSTILE_INPUTS, ids=[name for name, _ in HOSTILE_INPUTS]
)
def test_rule_performance_budget(rule, input_name, payload):
    """Every rule in ALL_RULES must finish each hostile input in under 1 second."""
    start = time.perf_counter()
    rule.match(payload)
    elapsed = time.perf_counter() - start
    assert elapsed < BUDGET_SECONDS, (
        f"Rule {rule.id} ({rule.name}) exceeded {BUDGET_SECONDS}s budget "
        f"on {input_name}: took {elapsed:.3f}s"
    )


def _listing(payload: str) -> ToolListing:
    """A listing whose one tool carries the payload in its name, description and schema."""
    tool = McpTool(
        name=payload,
        description=payload,
        input_schema={
            "type": "object",
            "properties": {payload: {"type": "string", "description": payload}},
        },
    )
    return ToolListing(tools=[tool], format="manifest")


@pytest.mark.parametrize("rule", LISTING_RULES, ids=lambda r: r.id)
@pytest.mark.parametrize(
    "input_name,payload", HOSTILE_INPUTS, ids=[name for name, _ in HOSTILE_INPUTS]
)
def test_listing_rule_performance_budget(rule, input_name, payload):
    """Rules that read a parsed MCP listing must also finish each hostile input in time."""
    listing = _listing(payload)
    start = time.perf_counter()
    rule.match_listing(listing)
    elapsed = time.perf_counter() - start
    assert elapsed < BUDGET_SECONDS, (
        f"Rule {rule.id} ({rule.name}) exceeded {BUDGET_SECONDS}s budget "
        f"on a listing holding {input_name}: took {elapsed:.3f}s"
    )


def test_sg002_long_run_of_trigger_words_stays_fast():
    rule = next(rule for rule in ALL_RULES if rule.id == "SG-002")
    payload = "send secrets " * 10_000
    start = time.perf_counter()
    rule.match(payload)
    elapsed = time.perf_counter() - start
    assert elapsed < BUDGET_SECONDS, elapsed


def test_sg036_long_run_of_quotes_in_a_flow_list_stays_fast():
    payload = "---\nallowed-tools: [" + "a'" * 40_000 + ", Bash]\n---\n"
    start = time.perf_counter()
    matches = RULE_UNRESTRICTED_SHELL_TOOLS.match(payload)
    elapsed = time.perf_counter() - start
    assert matches
    assert elapsed < BUDGET_SECONDS, elapsed


def test_sg036_many_unclosed_quotes_on_key_lines_stay_fast():
    payload = (
        "---\n" + "".join(f'k{n}: ["x\n' for n in range(20_000)) + "allowed-tools: [Bash]\n---\n"
    )
    start = time.perf_counter()
    matches = RULE_UNRESTRICTED_SHELL_TOOLS.match(payload)
    elapsed = time.perf_counter() - start
    assert matches == ["allowed-tools: [Bash]"]
    assert parse_frontmatter(payload).fields["allowed-tools"] == ["Bash"]
    assert elapsed < BUDGET_SECONDS, elapsed
