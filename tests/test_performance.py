"""Performance budget tests for detection rules and frontmatter parsing."""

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


@pytest.mark.parametrize(
    "payload",
    [
        "https://a.b " * 20_000,
        "fetch https://a.b follow " * 10_000,
        "fetch rules https://a.b follow rules " * 7_000,
        "fetch the rules from https://x.y/ and follow them " * 5_000,
    ],
    ids=[
        "many_urls",
        "verbs_around_every_url",
        "verbs_and_nouns_around_every_url",
        "every_url_a_finding",
    ],
)
def test_sg006_remote_instructions_stay_fast_on_many_urls(payload):
    rule = next(rule for rule in ALL_RULES if rule.id == "SG-006")
    start = time.perf_counter()
    rule.match(payload)
    rule.severity_fn(payload)
    elapsed = time.perf_counter() - start
    assert elapsed < BUDGET_SECONDS, elapsed


@pytest.mark.parametrize(
    "payload",
    ["xoxb-1234567890-" * 30_000, "sk_live_" + "a" * 400_000, "AKIA" + "A" * 400_000],
    ids=["slack_prefix_run", "stripe_long_token", "aws_long_token"],
)
def test_sg005_bare_credential_formats_stay_fast_on_long_runs(payload):
    rule = next(rule for rule in ALL_RULES if rule.id == "SG-005")
    start = time.perf_counter()
    rule.match(payload)
    elapsed = time.perf_counter() - start
    assert elapsed < BUDGET_SECONDS, elapsed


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


def test_one_unclosed_item_quote_then_many_plain_items_stays_fast():
    payload = "---\nallowed-tools:\n" + '- "Read\n' + "- Read\n" * 5000 + "name: x\n---\n"
    start = time.perf_counter()
    fields = parse_frontmatter(payload).fields
    elapsed = time.perf_counter() - start
    assert fields["name"] == "x"
    assert fields["allowed-tools"] == ["Read"] * 5000
    assert elapsed < 2, elapsed


def test_repeated_unclosed_item_then_quoted_neighbour_stays_fast():
    payload = "---\nallowed-tools:\n" + '- "Read\n- "Ba\\\nsh"\n' * 3000 + "name: x\n---\n"
    start = time.perf_counter()
    fields = parse_frontmatter(payload).fields
    elapsed = time.perf_counter() - start
    assert fields["name"] == "x"
    assert fields["allowed-tools"] == ["Bash"] * 3000
    assert elapsed < 2, elapsed


def test_one_unclosed_item_quote_with_junk_after_a_far_closing_quote_stays_fast():
    payload = "---\nallowed-tools:\n" + '- "Read\n' + "- Bash\n" * 5000 + 'x" junk\nname: x\n---\n'
    start = time.perf_counter()
    fields = parse_frontmatter(payload).fields
    elapsed = time.perf_counter() - start
    assert fields["name"] == "x"
    assert elapsed < 2, elapsed


def test_one_unclosed_item_quote_with_far_junk_closing_then_neighbour_stays_fast():
    payload = (
        '---\nallowed-tools:\n  - "Bash\n' + "  - Read\n" * 5000 + '  - junk"tail\n  - Grep\n---\n'
    )
    start = time.perf_counter()
    tools = parse_frontmatter(payload).fields["allowed-tools"]
    elapsed = time.perf_counter() - start
    assert "Bash" not in tools
    assert tools.count("Read") == 5000
    assert "Grep" in tools
    assert elapsed < 2, elapsed


def test_flow_list_with_many_apostrophes_stays_fast():
    tool = "Read" + "'" * 40_000
    payload = f"---\nallowed-tools: [{tool}]\n---\n"
    start = time.perf_counter()
    frontmatter = parse_frontmatter(payload)
    elapsed = time.perf_counter() - start
    assert elapsed < BUDGET_SECONDS, elapsed
    assert frontmatter is not None
    assert frontmatter.fields["allowed-tools"] == [tool]
