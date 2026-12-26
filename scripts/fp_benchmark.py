"""How often SkillShield flags skills that are known to be safe (#70).

The measurement core (Observation, scan_skill, summarize) scans local folders and never
touches the network. ``run_corpus`` and the command line below fetch the public skill
repositories listed in ``scripts/fp_corpus.json`` at their pinned commits with git, then
hand each skill to the core. Fetching is the only network use, and the scanner itself
stays offline.

    python scripts/fp_benchmark.py --out fp-report.json --markdown fp-report.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal

from skillshield.lock import SKILL_FILE
from skillshield.rules import Severity
from skillshield.scanner import SkillScanner

SEVERITIES = tuple(s.value for s in Severity)
Label = Literal["negative", "risk", "uncertain"]
Verdict = Literal["false_positive", "valid", "unresolved"]
MAX_FILE_BYTES = 256 * 1024
MAX_FILES = 128
MAX_TOTAL_BYTES = 1024 * 1024


@dataclass(frozen=True)
class Review:
    verdict: Verdict
    rationale: str

    def __post_init__(self):
        if (
            self.verdict not in ("false_positive", "valid", "unresolved")
            or not self.rationale.strip()
        ):
            raise ValueError("Invalid adjudication")


@dataclass(frozen=True)
class Alert:
    path: str
    rule_id: str
    severity: str
    lines: tuple[int, ...]
    review: Review

    def __post_init__(self):
        if self.severity not in SEVERITIES:
            raise ValueError("Unknown finding severity")
        if not self.path or not self.rule_id:
            raise ValueError("Finding identity required")

    @property
    def key(self):
        return self.path, self.rule_id


@dataclass(frozen=True)
class Observation:
    skill_id: str
    label: Label
    rationale: str
    files: tuple[tuple[str, str], ...] = ()
    alerts: tuple[Alert, ...] = ()
    errors: tuple[str, ...] = ()
    incomplete: tuple[str, ...] = ()
    excluded: str = ""

    def __post_init__(self):
        if not self.skill_id or self.label not in ("negative", "risk", "uncertain"):
            raise ValueError("Invalid skill identity or label")
        if not self.rationale.strip():
            raise ValueError("Independent review rationale required")
        if self.excluded and (self.files or self.alerts or self.errors or self.incomplete):
            raise ValueError("Excluded skills must not carry scan results")
        if len({a.key for a in self.alerts}) != len(self.alerts):
            raise ValueError("Duplicate file/rule adjudication")
        if not self.excluded and not self.files and not self.errors:
            raise ValueError("Missing scan evidence")
        if self.label == "negative" and any(a.review.verdict == "valid" for a in self.alerts):
            raise ValueError("Negative label contradicts a valid risk finding")


def inventory(root: Path) -> tuple[tuple[str, str], ...]:
    """Bounded inventory for isolated, static local fixtures; reject links and special files."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError("A real skill directory is required")
    if not (root / "SKILL.md").is_file() or (root / "SKILL.md").is_symlink():
        raise ValueError("A regular SKILL.md is required")
    files = []
    total = 0

    def fail(error):
        raise error

    for directory, dirs, names in os.walk(root, followlinks=False, onerror=fail):
        for name in sorted(dirs + names):
            path = Path(directory) / name
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                if (path / "SKILL.md").exists():
                    raise ValueError("Nested skill root")
                continue
            if not stat.S_ISREG(info.st_mode):
                raise ValueError("Links and special files are not allowed")
            total += info.st_size
            if len(files) >= MAX_FILES or info.st_size > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
                raise ValueError("Fixture size limit exceeded")
            data = path.read_bytes()
            if len(data) != info.st_size:
                raise ValueError("Fixture changed during inventory")
            files.append((path.relative_to(root).as_posix(), hashlib.sha256(data).hexdigest()))
    return tuple(sorted(files))


def scan_skill(
    root: Path,
    skill_id: str,
    label: Label,
    rationale: str,
    reviews: dict[tuple[str, str], Review],
) -> Observation:
    """Scan once using upstream's public Python API, without suppressions.

    Batch CLI JSON omits line locations; the public result objects retain them.
    The adjudication unit is an entire file/rule finding, including all its matches.
    Mixed or uncertain matches must remain unresolved.
    """
    before = ()
    try:
        before = inventory(root)
        batch = SkillScanner(min_severity=Severity.INFO).scan_directory(root)
        after = inventory(root)
    except OSError as exc:
        # Keep failed attempts in the report without leaking absolute paths.
        return Observation(
            skill_id,
            label,
            rationale,
            before,
            errors=(f"{type(exc).__name__} during inventory or scan",),
        )
    if after != before:
        raise ValueError("Fixture changed during scan")
    errors = []
    incomplete = set(batch.metadata.get("unscanned", []))
    alerts = []
    seen = set()
    for result in batch.results:
        if result.risk_level == "ERROR" or result.error:
            errors.append(result.skill_name)
        if not result.scan_complete:
            incomplete.add(result.skill_name)
        if result.accepted:
            raise ValueError("Suppressed findings are forbidden")
        seen.add(result.skill_name)
        for finding in result.findings:
            key = result.skill_name, finding.rule_id
            alerts.append(
                Alert(
                    *key,
                    finding.severity.value,
                    tuple(sorted(set(finding.line_numbers))),
                    reviews.get(key, Review("unresolved", "Not adjudicated")),
                )
            )
    incomplete.update(path for path, _ in before if path not in seen)
    unverified = set(errors) | incomplete
    missing_reviews = set(reviews) - {a.key for a in alerts}
    if any(path not in unverified for path, _ in missing_reviews):
        raise ValueError("Adjudication refers to absent finding")
    if not batch.results:
        errors.append("No scan results")
    return Observation(
        skill_id,
        label,
        rationale,
        before,
        tuple(sorted(alerts, key=lambda a: a.key)),
        tuple(sorted(set(errors))),
        tuple(sorted(incomplete)),
    )


def rate(numerator: int, denominator: int) -> dict:
    return {
        "numerator": numerator,
        "denominator": denominator,
        "rate": numerator / denominator if denominator else None,
    }


def summarize(observations: list[Observation]) -> dict:
    """Use distinct skills as units; do not infer ground truth from scanner output."""
    rows = sorted(observations, key=lambda o: o.skill_id)
    if len({o.skill_id for o in rows}) != len(rows):
        raise ValueError("Duplicate skill identity")
    attempted = [o for o in rows if not o.excluded]
    successful = [o for o in attempted if not o.errors]
    complete = [o for o in successful if not o.incomplete]
    negatives = [
        o
        for o in complete
        if o.label == "negative" and all(a.review.verdict == "false_positive" for a in o.alerts)
    ]
    flagged = [o for o in successful if o.alerts]
    by_rule = {}
    for rule in sorted({a.rule_id for o in successful for a in o.alerts}):
        by_rule[rule] = {
            "skills": sum(any(a.rule_id == rule for a in o.alerts) for o in successful),
            "finding_groups": sum(a.rule_id == rule for o in successful for a in o.alerts),
        }
    thresholds = {}
    for index, severity in enumerate(SEVERITIES):
        at_or_above = set(SEVERITIES[: index + 1])
        thresholds[severity] = {
            "exact_severity_skills": sum(
                any(a.severity == severity for a in o.alerts) for o in successful
            ),
            "alert_rate": rate(
                sum(any(a.severity in at_or_above for a in o.alerts) for o in successful),
                len(successful),
            ),
            "false_positive_rate": rate(
                sum(
                    any(
                        a.severity in at_or_above and a.review.verdict == "false_positive"
                        for a in o.alerts
                    )
                    for o in negatives
                ),
                len(negatives),
            ),
        }
    return {
        "schema_version": 1,
        "scope": "synthetic-only; observed static findings; no population inference",
        "counts": {
            "candidates": len(rows),
            "attempted": len(attempted),
            "failed": len(attempted) - len(successful),
            "successful": len(successful),
            "incomplete": sum(bool(o.incomplete) for o in attempted),
            "complete_successful": len(complete),
            "excluded": len(rows) - len(attempted),
            "eligible_negatives": len(negatives),
        },
        "alert_rate": rate(len(flagged), len(successful)),
        "complete_alert_rate": rate(sum(bool(o.alerts) for o in complete), len(complete)),
        "negative_exclusions": {
            o.skill_id: (
                "excluded"
                if o.excluded
                else (
                    "failed"
                    if o.errors
                    else "incomplete" if o.incomplete else "unresolved_adjudication"
                )
            )
            for o in rows
            if o.label == "negative" and o not in negatives
        },
        "labels": {
            label: sum(o.label == label for o in rows)
            for label in ("negative", "risk", "uncertain")
        },
        "thresholds": thresholds,
        "by_rule": by_rule,
        "skills": [
            {
                "skill_id": o.skill_id,
                "label": o.label,
                "rationale": o.rationale,
                "excluded": o.excluded,
                "files": dict(sorted(o.files)),
                "errors": sorted(o.errors),
                "incomplete": sorted(o.incomplete),
                "alerts": [
                    {
                        "path": a.path,
                        "rule_id": a.rule_id,
                        "severity": a.severity,
                        "lines": sorted(set(a.lines)),
                        "verdict": a.review.verdict,
                        "rationale": a.review.rationale,
                    }
                    for a in sorted(o.alerts, key=lambda a: a.key)
                ],
            }
            for o in rows
        ],
    }


def normalized_bytes(report: dict) -> bytes:
    """Stable UTF-8 bytes; exclude timing, snippets and absolute paths."""
    return (
        json.dumps(report, sort_keys=True, ensure_ascii=True, indent=2, allow_nan=False) + "\n"
    ).encode("utf-8")


# ── Running the benchmark on the pinned public corpus ──────────────

CORPUS_FILE = Path(__file__).with_name("fp_corpus.json")
REVIEWS_FILE = Path(__file__).with_name("fp_reviews.json")
_HEX = set("0123456789abcdef")


def load_corpus(path: Path = CORPUS_FILE) -> list[dict]:
    """The repositories to measure: each has repo and a full commit, or a local path."""
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data["repositories"]
    for entry in entries:
        if "path" not in entry:
            commit = entry.get("commit", "")
            if len(commit) != 40 or not set(commit) <= _HEX:
                raise ValueError(f"{entry.get('repo')}: pin a full 40-character commit")
        if not str(entry.get("rationale", "")).strip():
            raise ValueError(f"{entry.get('repo') or entry.get('path')}: provide corpus provenance")
    return entries


# The report's existing files mapping is the independent assessment's content identity.
SkillLabel = tuple[Label, str, dict[str, str]]


def _read_assessments(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_reviews(data: dict) -> dict[str, dict[tuple[str, str], Review]]:
    reviews: dict[str, dict[tuple[str, str], Review]] = {}
    for item in data.get("reviews", []):
        key = (item["path"], item["rule_id"])
        reviews.setdefault(item["skill_id"], {})[key] = Review(item["verdict"], item["rationale"])
    return reviews


def _parse_skill_labels(data: dict) -> dict[str, SkillLabel]:
    labels = {}
    for item in data.get("skill_labels", []):
        skill_id, label, rationale = item["skill_id"], item["label"], item["rationale"]
        files = item.get("files", {})
        if (
            not skill_id.strip()
            or skill_id in labels
            or label not in ("negative", "risk", "uncertain")
            or not rationale.strip()
            or not isinstance(files, dict)
            or any(
                not path
                or not isinstance(digest, str)
                or len(digest) != 64
                or not set(digest) <= _HEX
                for path, digest in files.items()
            )
        ):
            raise ValueError("Invalid or duplicate independent skill assessment")
        labels[skill_id] = (label, rationale, files)
    return labels


def load_assessments(
    path: Path = REVIEWS_FILE,
) -> tuple[dict[str, dict[tuple[str, str], Review]], dict[str, SkillLabel]]:
    """Read both assessment components from one saved document snapshot."""
    data = _read_assessments(path)
    return _parse_reviews(data), _parse_skill_labels(data)


def load_reviews(path: Path = REVIEWS_FILE) -> dict[str, dict[tuple[str, str], Review]]:
    """Load verdicts only. Use load_assessments when both components are needed."""
    return _parse_reviews(_read_assessments(path))


def load_skill_labels(path: Path = REVIEWS_FILE) -> dict[str, SkillLabel]:
    """Load labels only. Use load_assessments when both components are needed."""
    return _parse_skill_labels(_read_assessments(path))


def fetch(entry: dict, cache: Path) -> Path:
    """A checkout of the entry's repository at its pinned commit, made with git."""
    if "path" in entry:
        return Path(entry["path"])
    target = cache / entry["repo"].replace("/", "__") / entry["commit"]
    if (target / ".git").is_dir():
        return target
    target.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"}

    def git(*args: str) -> None:
        subprocess.run(["git", "-C", str(target), *args], check=True, env=env)

    git("init", "-q")
    git("fetch", "-q", "--depth", "1", f"https://github.com/{entry['repo']}", entry["commit"])
    git("checkout", "-q", "FETCH_HEAD")
    return target


def skill_dirs(root: Path) -> list[Path]:
    """Every skill under root: a folder with a SKILL.md, measured on its own.

    The lock groups an Agent Plugins plugin's skills into one unit; the benchmark counts
    skills, so it finds them by SKILL.md. A linked folder is listed, and the core records
    it as not measured.
    """
    found: list[Path] = []
    for directory, dirs, files in os.walk(root):
        current = Path(directory)
        dirs[:] = sorted(d for d in dirs if d != ".git")
        if SKILL_FILE in files:
            found.append(current)
            dirs.clear()
            continue
        found.extend(
            current / d
            for d in dirs
            if (current / d).is_symlink() and (current / d / SKILL_FILE).exists()
        )
    return sorted(found)


def run_corpus(
    entries: list[dict],
    cache: Path,
    reviews: dict[str, dict[tuple[str, str], Review]] | None = None,
    skill_labels: dict[str, SkillLabel] | None = None,
) -> dict:
    """Scan every skill without inferring negative ground truth from its publisher.

    A valid finding makes the observation a risk, even if a prior independent
    assessment was negative. It never removes scan evidence.
    Inventory exclusions keep their existing meaning.
    """
    reviews = reviews or {}
    skill_labels = skill_labels or {}
    rows: list[Observation] = []
    for entry in entries:
        root = fetch(entry, cache)
        name = entry.get("repo") or root.name
        for skill in skill_dirs(root):
            relative = skill.relative_to(root).as_posix()
            skill_id = f"{name}/{relative}" if relative != "." else name
            label = "uncertain"
            rationale = f"Publisher provenance only: {entry['rationale']}"
            assessment = skill_labels.get(skill_id)
            try:
                observation = scan_skill(
                    skill, skill_id, "uncertain", rationale, reviews.get(skill_id, {})
                )
            except ValueError as exc:
                observation = Observation(skill_id, label, rationale, excluded=str(exc))
            else:
                if assessment is not None:
                    assessed_label, assessed_rationale, assessed_files = assessment
                    if assessed_files and assessed_files == dict(observation.files):
                        label, rationale = assessed_label, assessed_rationale
                    else:
                        rationale += " Independent assessment missing matching file inventory."
                if any(alert.review.verdict == "valid" for alert in observation.alerts):
                    label = "risk"
                    rationale += " At least one finding was adjudicated valid."
                observation = replace(observation, label=label, rationale=rationale)
            rows.append(observation)
    report = summarize(rows)
    report["scope"] = "fixed corpus; observed static findings; no population inference"
    report["corpus"] = [
        {key: entry[key] for key in ("repo", "commit", "path") if key in entry} for entry in entries
    ]
    return report


def _percent(value: dict) -> str:
    if value["rate"] is None:
        return "n/a"
    return f"{value['numerator']} of {value['denominator']} ({value['rate']:.1%})"


def markdown(report: dict, date: str) -> str:
    """A short dated summary for docs/false-positives.md and the workflow summary."""
    counts = report["counts"]
    lines = [
        f"### Results on {date}",
        "",
        f"{counts['successful']} skills scanned from {len(report['corpus'])} repositories; "
        f"{counts['excluded']} could not be measured and {counts['failed']} failed.",
        "",
        "| Skills flagged at | Count |",
        "|---|---|",
    ]
    for severity in ("critical", "high", "medium", "low"):
        lines.append(
            f"| {severity.upper()} or above | {_percent(report['thresholds'][severity]['alert_rate'])} |"
        )
    lines += ["", "| Rule | Skills | Findings |", "|---|---|---|"]
    ranked = sorted(report["by_rule"].items(), key=lambda item: (-item[1]["skills"], item[0]))
    for rule, row in ranked:
        lines.append(f"| {rule} | {row['skills']} | {row['finding_groups']} |")
    lines += ["", "| Repository | Commit |", "|---|---|"]
    for entry in report["corpus"]:
        if "repo" in entry:
            lines.append(
                f"| [{entry['repo']}](https://github.com/{entry['repo']}) | `{entry['commit'][:12]}` |"
            )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corpus", type=Path, default=CORPUS_FILE)
    parser.add_argument("--reviews", type=Path, default=REVIEWS_FILE)
    parser.add_argument("--cache", type=Path, help="Where to keep the checkouts")
    parser.add_argument("--out", type=Path, help="Write the full report as JSON")
    parser.add_argument("--markdown", type=Path, help="Write the dated summary as Markdown")
    parser.add_argument("--date", default="", help="The date for the summary (default: today)")
    args = parser.parse_args(argv)
    from datetime import date

    with tempfile.TemporaryDirectory() as scratch:
        cache = args.cache or Path(scratch)
        reviews, skill_labels = load_assessments(args.reviews)
        report = run_corpus(
            load_corpus(args.corpus),
            cache,
            reviews,
            skill_labels,
        )
    if args.out:
        args.out.write_bytes(normalized_bytes(report))
    summary = markdown(report, args.date or date.today().isoformat())
    if args.markdown:
        args.markdown.write_text(summary, encoding="utf-8")
    sys.stdout.write(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
