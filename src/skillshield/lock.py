"""Lock skills or a saved MCP tool listing, and report what changed since."""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import stat
from datetime import datetime, timezone
from pathlib import Path

from skillshield import __version__
from skillshield.ci import _is_scanned, highest_level
from skillshield.frontmatter import declared_tools, parse_frontmatter
from skillshield.ignore import _FINGERPRINT_RE, IgnoreFile, finding_fingerprint
from skillshield.mcp import parse_listing
from skillshield.models import SkillScanResult
from skillshield.scanner import COMPILED_PYTHON_EXTENSIONS, SkillScanner, _dir_is_skipped

LOCK_VERSION = 1
SKILL_FILE = "SKILL.md"

_CHUNK_SIZE = 1 << 20


class LockError(Exception):
    """A skill could not be locked."""


def _raise(error: OSError) -> None:
    raise error


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _has_skill_file(directory: Path) -> bool:
    # A listing, not a lookup, so SKILL.md is matched case-sensitively on every OS.
    return SKILL_FILE in os.listdir(directory)


# An Agent Plugins manifest names its schema, and so the version it targets.
_PLUGIN_FILE = "plugin.json"
_PLUGIN_SCHEMA_PREFIX = "https://agent-plugins.org/schemas/"


def _is_plugin(directory: Path, manifest_hashes: dict[Path, str] | None) -> bool:
    """Whether a directory is an Agent Plugins plugin: a plugin.json whose $schema is the spec's.

    A plugin carries skills, an mcp.json and client folders such as com.example.client/,
    so it is locked as one unit, and a change to any of them is reported.
    """
    try:
        if _PLUGIN_FILE not in os.listdir(directory):
            return False
        manifest = directory / _PLUGIN_FILE
        raw = manifest.read_bytes()
        if manifest_hashes is not None:
            # Rescan can reuse this read rather than opening an unchanged manifest twice.
            manifest_hashes[manifest] = f"sha256:{hashlib.sha256(raw).hexdigest()}"
        data = json.loads(raw)
    except (OSError, ValueError, RecursionError):
        return False
    schema = data.get("$schema") if isinstance(data, dict) else None
    return isinstance(schema, str) and schema.startswith(_PLUGIN_SCHEMA_PREFIX)


def _is_unit(directory: Path, manifest_hashes: dict[Path, str] | None) -> bool:
    return _has_skill_file(directory) or _is_plugin(directory, manifest_hashes)


def find_skills(target: Path, *, manifest_hashes: dict[Path, str] | None = None) -> list[Path]:
    """Directories under target that hold a SKILL.md, or that are Agent Plugins plugins.

    A SKILL.md inside a skill is part of that skill, not a skill of its own, and the skills
    inside a plugin are part of the plugin. A symbolic link to a skill or plugin directory
    counts as that unit; other linked directories are not followed.
    """
    if _is_unit(target, manifest_hashes):
        return [target]
    skills = []
    for root, dirs, files in os.walk(target, onerror=_raise):
        current = Path(root)
        if current != target and (
            SKILL_FILE in files or (_PLUGIN_FILE in files and _is_plugin(current, manifest_hashes))
        ):
            skills.append(current)
            dirs.clear()
            continue
        kept = []
        for d in dirs:
            path = current / d
            if path.is_symlink():
                if _is_unit(path, manifest_hashes):
                    skills.append(path)
            elif not _dir_is_skipped(path):
                kept.append(d)
        dirs[:] = kept
    return sorted(skills)


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(_CHUNK_SIZE):
            digest.update(chunk)
    return f"sha256:{digest.hexdigest()}"


# The frontmatter fields lock records, as the skill declares them to the agent.
_DECLARED_TEXT_FIELDS = ("name", "description")
_DECLARED_TOOLS_FIELD = "allowed-tools"


def read_declared(skill: Path) -> dict | None:
    """The name, description and allowed tools a skill's SKILL.md declares.

    An agent loads the name and description of every installed skill, and the allowed
    tools are what it may run without asking, so a change to any of them matters more
    than an edited sentence. Returns None when the directory has no SKILL.md of its
    own, and an empty dict when it has one with no frontmatter, or none of these fields.
    Raises OSError when the SKILL.md is there but cannot be read.
    """
    path = skill / SKILL_FILE
    try:
        # stat, not lstat: a linked SKILL.md is read as scan reads it, but a FIFO is not.
        if not _has_skill_file(skill) or not stat.S_ISREG(path.stat().st_mode):
            return None
    except OSError:
        return None
    # A SKILL.md that is there but cannot be read fails, as hashing it would: an entry
    # written without "declared" would be compared as a legacy lock from then on.
    text = path.read_bytes().decode("utf-8", errors="replace")
    frontmatter = parse_frontmatter(text)
    if frontmatter is None:
        return {}
    declared: dict = {}
    for key in _DECLARED_TEXT_FIELDS:
        value = frontmatter.fields.get(key)
        if isinstance(value, str):
            declared[key] = value
    if _DECLARED_TOOLS_FIELD in frontmatter.fields:
        declared[_DECLARED_TOOLS_FIELD] = declared_tools(frontmatter.fields[_DECLARED_TOOLS_FIELD])
    return declared


def _scan_files(
    skill: Path,
    scanner: SkillScanner,
    exclude: tuple[int, int] | None,
    *,
    previous: dict[str, str] | None = None,
    manifest_hashes: dict[Path, str] | None = None,
) -> tuple[dict[str, str], dict[str, SkillScanResult]]:
    """Hash every file, scanning only additions and edits when given previous hashes.

    Files in skipped directories are left out, except compiled Python, which the
    scanner reads wherever it sits. Symbolic links are recorded by where they
    point, and linked directories are not walked. exclude is the (device, inode)
    of the lock file, left out when it sits inside the skill.
    """
    files: dict[str, str] = {}
    results = {}
    skipped = {skill: False}
    for root, dirs, names in os.walk(skill, onerror=_raise):
        current = Path(root)
        in_skipped = skipped[current]
        for d in list(dirs):
            path = current / d
            if path.is_symlink():
                dirs.remove(d)
                names.append(d)
            else:
                skipped[path] = in_skipped or _dir_is_skipped(path)
        for name in names:
            path = current / name
            if in_skipped and path.suffix.lower() not in COMPILED_PYTHON_EXTENSIONS:
                continue
            info = path.lstat()
            if (info.st_dev, info.st_ino) == exclude:
                continue
            key = path.relative_to(skill).as_posix()
            if stat.S_ISLNK(info.st_mode):
                files[key] = f"symlink:{os.readlink(path).replace(os.sep, '/')}"
            elif stat.S_ISREG(info.st_mode):
                cached = manifest_hashes.get(path) if manifest_hashes is not None else None
                files[key] = cached or _hash_file(path)
            else:
                raise LockError(f"{path} is not a regular file, a directory or a symbolic link")
            if previous is not None and files[key] == previous.get(key):
                continue
            if stat.S_ISLNK(info.st_mode) and not path.is_file():
                continue
            if _is_scanned(path, skill):
                results[key] = scanner.scan_file(path)
    unreadable = [str(skill / key) for key, r in results.items() if r.risk_level == "ERROR"]
    if unreadable:
        raise LockError(f"could not scan {', '.join(unreadable)}")
    return files, results


def lock_skill(
    skill: Path,
    scanner: SkillScanner,
    exclude: tuple[int, int] | None = None,
    *,
    allow_incomplete_domains: bool = False,
    incomplete: list[str] | None = None,
) -> dict:
    """Record hashes, risk and finding fingerprints relative to one skill.

    The risk level comes from scanning the recorded files, and the files they link to,
    as scan does. What a scan limit left out is added to incomplete.
    """
    from skillshield.scanner import _LISTING_URL_DECODE_WARNING

    files, results = _scan_files(skill, scanner, exclude)
    incomplete_domains = [
        str(skill / key)
        for key, r in results.items()
        if not r.scan_complete and _LISTING_URL_DECODE_WARNING in r.scan_warning
    ]
    if incomplete_domains and not allow_incomplete_domains:
        raise LockError(
            f"incomplete domain inventory for {', '.join(incomplete_domains)}: "
            f"{_LISTING_URL_DECODE_WARNING}"
        )
    if incomplete is not None:
        incomplete += [
            f"{skill / key}: {r.scan_warning}" for key, r in results.items() if r.scan_warning
        ]
    root = str(skill.resolve(strict=False))
    domains = sorted(
        {
            domain
            for key, result in results.items()
            if result.domains and _is_within(str((skill / key).resolve(strict=False)), root)
            for domain in result.domains
        }
    )
    fingerprints = sorted(
        {
            finding_fingerprint(finding, key)
            for key, result in results.items()
            for finding in result.findings
        }
    )
    entry: dict = {
        "files": dict(sorted(files.items())),
        "risk_level": highest_level(list(results.values())),
    }
    if fingerprints:
        entry["findings"] = fingerprints
    if domains:
        entry["domains"] = domains
    declared = read_declared(skill)
    if declared is not None:
        entry["declared"] = declared
    return entry


def _lock_identity(lock_file: Path) -> tuple[int, int] | None:
    try:
        # lstat, because os.replace replaces a link at that path, not the file it points to.
        info = lock_file.lstat()
        # st_ino is only unique when it is non-zero, so 0 cannot identify the file.
        return (info.st_dev, info.st_ino) if info.st_ino else None
    except FileNotFoundError:
        return None


def _skill_key(skill: Path, lock_file: Path) -> str:
    lock_dir = Path(os.path.abspath(lock_file)).parent
    try:
        return Path(os.path.relpath(os.path.abspath(skill), lock_dir)).as_posix()
    except ValueError as exc:  # Windows: the skill and the lock file are on different drives
        raise LockError(f"{skill} and {lock_file} must be on the same drive") from exc


def build_lock(
    skills: list[Path],
    lock_file: Path,
    folders: frozenset[Path] = frozenset(),
    *,
    allow_incomplete_domains: bool = False,
    incomplete: list[str] | None = None,
) -> dict:
    """The lock for the given skills, with paths relative to the lock file.

    A path in folders was locked with --folder: it is one unit whether or not it
    holds a SKILL.md, and its entry says so, so verify treats it the same way.
    """
    scanner = SkillScanner()
    exclude = _lock_identity(lock_file)
    entries = {}
    for skill in skills:
        key = _skill_key(skill, lock_file)
        entries[key] = lock_skill(
            skill,
            scanner,
            exclude,
            allow_incomplete_domains=allow_incomplete_domains,
            incomplete=incomplete,
        )
        if skill in folders:
            entries[key]["folder"] = True
    return {
        "lock_version": LOCK_VERSION,
        "skillshield_version": __version__,
        "locked_at": _now(),
        "skills": entries,
    }


def _is_declared(declared: object) -> bool:
    return (
        isinstance(declared, dict)
        and all(isinstance(declared.get(key, ""), str) for key in _DECLARED_TEXT_FIELDS)
        and isinstance(declared.get(_DECLARED_TOOLS_FIELD, []), list)
        and all(isinstance(tool, str) for tool in declared.get(_DECLARED_TOOLS_FIELD, []))
    )


def _fingerprint(value: object) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return "sha256:" + hashlib.sha256(data.encode("utf-8")).hexdigest()


def build_tool_lock(target: Path) -> dict:
    """Fingerprint the fields an agent reads, keeping no description or schema text."""
    if not stat.S_ISREG(target.stat().st_mode):
        raise LockError(f"{target} is not a regular file")
    try:
        listing = parse_listing(target.read_text(encoding="utf-8"), target.suffix, target.name)
        if listing is None or not listing.has_tools:
            raise LockError(f"{target} is not an MCP tool listing")
        tools = {}
        for tool in listing.tools:
            if not tool.name.strip() or tool.name in tools:
                raise LockError(f"{target} has an empty or duplicate tool name: {tool.name!r}")
            if "description" in tool.raw and tool.description is None:
                raise LockError(f"{target}: invalid description for {tool.name!r}")
            if "inputSchema" in tool.raw and tool.input_schema is None:
                raise LockError(f"{target}: invalid inputSchema for {tool.name!r}")
            description = _fingerprint(tool.description)
            schema = _fingerprint(tool.input_schema)
            tools[tool.name] = {
                "fingerprint": _fingerprint([tool.name, description, schema]),
                "description": description,
                "inputSchema": schema,
            }
    except (ValueError, RecursionError) as exc:
        raise LockError(f"could not read tool listing {target}: {exc}") from exc
    return {
        "lock_version": LOCK_VERSION,
        "skillshield_version": __version__,
        "locked_at": _now(),
        "tools": tools,
    }


def _is_tool_entry(name: str, entry: object) -> bool:
    if not name.strip() or not isinstance(entry, dict):
        return False
    for part in ("description", "inputSchema"):
        digest = entry.get(part)
        if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            return False
    return entry.get("fingerprint") == _fingerprint(
        [name, entry["description"], entry["inputSchema"]]
    )


def _compare_tools(old: dict, new: dict) -> dict:
    changes = {}
    for name in sorted(old.keys() | new.keys()):
        if name not in old:
            changes[name] = {"change": "added", "severity": "HIGH"}
        elif name not in new:
            changes[name] = {"change": "removed", "severity": "MEDIUM"}
        elif old[name]["fingerprint"] != new[name]["fingerprint"]:
            parts = [k for k in ("description", "inputSchema") if old[name][k] != new[name][k]]
            changes[name] = {
                "change": "changed",
                "parts": parts,
                "severity": "HIGH" if "description" in parts else "MEDIUM",
            }
    return {"changed": bool(changes), "tools": changes}


def _is_skill_entry(entry: object) -> bool:
    return (
        isinstance(entry, dict)
        and isinstance(entry.get("files"), dict)
        and all(isinstance(value, str) for value in entry["files"].values())
        and not any("\0" in name for name in entry["files"])
        and isinstance(entry.get("risk_level"), str)
        and isinstance(entry.get("findings", []), list)
        and all(
            isinstance(fp, str) and _FINGERPRINT_RE.fullmatch(fp)
            for fp in entry.get("findings", [])
        )
        # type() and not isinstance(), because JSON 1 is not a folder mark.
        and type(entry.get("folder", False)) is bool
        and (
            "domains" not in entry
            or (
                isinstance(entry["domains"], list)
                and all(isinstance(domain, str) for domain in entry["domains"])
            )
        )
        and ("declared" not in entry or _is_declared(entry["declared"]))
    )


def read_lock(lock_file: Path) -> dict:
    """Read and check a lock file written by write_lock."""
    try:
        # Checked first, so a FIFO is refused instead of blocking the read.
        if not stat.S_ISREG(lock_file.stat().st_mode):
            raise LockError(f"{lock_file} is not a regular file")
        data = json.loads(lock_file.read_bytes())
    except FileNotFoundError as exc:
        raise LockError(f"{lock_file} not found; run skillshield lock first") from exc
    except OSError as exc:
        raise LockError(f"could not read {lock_file}: {exc}") from exc
    except (ValueError, RecursionError) as exc:
        raise LockError(f"{lock_file} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise LockError(f"{lock_file} is not a skillshield lock file")
    version = data.get("lock_version")
    # type() and not ==, because JSON true and 1.0 both compare equal to 1.
    if type(version) is not int or version != LOCK_VERSION:
        raise LockError(
            f"{lock_file} has lock_version {version!r}; this skillshield reads {LOCK_VERSION}"
        )
    if not isinstance(data.get("skillshield_version", ""), str):
        raise LockError(f"{lock_file} is not a skillshield lock file")
    if "tools" in data:
        tools = data["tools"]
        if (
            "skills" in data
            or not isinstance(tools, dict)
            or not all(_is_tool_entry(name, entry) for name, entry in tools.items())
        ):
            raise LockError(f"{lock_file} is not a skillshield tool lock file")
        return data
    skills = data.get("skills")
    if (
        not isinstance(skills, dict)
        or not all(map(_is_skill_entry, skills.values()))
        or any("\0" in key for key in skills)
    ):
        raise LockError(f"{lock_file} is not a skillshield lock file")
    return data


def diff_lock_domains(previous: dict | None, current: dict) -> dict[str, dict[str, list[str]]]:
    """Return per-skill added and removed external domains relative to ``previous``."""
    if not isinstance(previous, dict):
        return {}
    prev_skills = previous.get("skills")
    curr_skills = current.get("skills")
    if not isinstance(prev_skills, dict) or not isinstance(curr_skills, dict):
        return {}
    changes: dict[str, dict[str, list[str]]] = {}
    for skill_key in sorted(set(prev_skills) | set(curr_skills)):
        prev_entry = (
            prev_skills.get(skill_key) if isinstance(prev_skills.get(skill_key), dict) else {}
        )
        curr_entry = (
            curr_skills.get(skill_key) if isinstance(curr_skills.get(skill_key), dict) else {}
        )
        raw_old = prev_entry.get("domains")
        raw_new = curr_entry.get("domains")
        old_domains = (
            {d for d in raw_old if isinstance(d, str)} if isinstance(raw_old, list) else set()
        )
        new_domains = (
            {d for d in raw_new if isinstance(d, str)} if isinstance(raw_new, list) else set()
        )
        added = sorted(new_domains - old_domains)
        removed = sorted(old_domains - new_domains)
        if added or removed:
            changes[skill_key] = {"added": added, "removed": removed}
    return changes


def write_lock(lock: dict, lock_file: Path) -> None:
    """Write the lock as sorted JSON, replacing any old file in one step.

    When nothing but the time would change, the previous locked_at is kept, so
    locking the same skills again gives a byte-identical file.
    """
    try:
        previous = read_lock(lock_file)
    except LockError:
        previous = None
    if previous is not None and "locked_at" in previous:
        if {**previous, "locked_at": lock["locked_at"]} == lock:
            lock = {**lock, "locked_at": previous["locked_at"]}
    data = (json.dumps(lock, indent=2, sort_keys=True) + "\n").encode("utf-8")
    lock_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = lock_file.with_name(f".{lock_file.name}.{secrets.token_hex(8)}.tmp")
    # O_EXCL refuses a file or link planted at that name. mkstemp does too, but it
    # creates the file 0600, and the lock should get the usual umask mode.
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o666)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
        os.replace(tmp, lock_file)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def _compare_declared(locked: dict, current: dict) -> dict:
    """What changed in the name, description and allowed tools a skill declares.

    A lock written before SkillShield recorded them has no "declared" entry, and is
    not compared, so upgrading does not report every skill's tools as added.
    """
    if "declared" not in locked:
        return {}
    old, new = locked["declared"], current.get("declared") or {}
    changes: dict = {}
    old_tools = old.get(_DECLARED_TOOLS_FIELD, [])
    new_tools = new.get(_DECLARED_TOOLS_FIELD, [])
    added = sorted(set(new_tools) - set(old_tools))
    removed = sorted(set(old_tools) - set(new_tools))
    if added:
        # A skill that can now run more without asking stands out in the summary.
        changes["tools_added"] = added
        changes["severity"] = "HIGH"
    if removed:
        changes["tools_removed"] = removed
    for key in _DECLARED_TEXT_FIELDS:
        if old.get(key) != new.get(key):
            changes[key] = {"locked": old.get(key), "current": new.get(key)}
    return changes


def _compare_skill(locked: dict, current: dict) -> dict | None:
    old, new = locked["files"], current["files"]
    changes = {
        "added": sorted(new.keys() - old.keys()),
        "removed": sorted(old.keys() - new.keys()),
        "changed": sorted(name for name in old.keys() & new.keys() if old[name] != new[name]),
        "risk_level": {"locked": locked["risk_level"], "current": current["risk_level"]},
    }
    declared = _compare_declared(locked, current)
    if declared:
        changes["declared"] = declared
    unchanged = locked["risk_level"] == current["risk_level"]
    if (
        unchanged
        and not declared
        and not (changes["added"] or changes["removed"] or changes["changed"])
    ):
        return None
    return changes


def compare_locks(locked: dict, current: dict) -> dict:
    """What changed from the locked skills to the current ones."""
    old, new = locked["skills"], current["skills"]
    skills = {}
    for key in sorted(old.keys() & new.keys()):
        changes = _compare_skill(old[key], new[key])
        if changes is not None:
            skills[key] = changes
    new_skills = sorted(new.keys() - old.keys())
    missing_skills = sorted(old.keys() - new.keys())
    return {
        "changed": bool(skills or new_skills or missing_skills),
        "missing_skills": missing_skills,
        "new_skills": new_skills,
        "skills": skills,
    }


def _is_within(path: str, directory: str) -> bool:
    path, directory = os.path.normcase(path), os.path.normcase(directory)
    try:
        return os.path.commonpath([path, directory]) == directory
    except ValueError:  # Windows: different drives
        return False


def _identity(path: str) -> tuple[int, int] | None:
    try:
        info = os.stat(path)
    except (OSError, ValueError):
        return None
    return (info.st_dev, info.st_ino) if info.st_ino else None


def _ancestors(path: str):
    while True:
        yield path
        parent = os.path.dirname(path)
        if parent == path:
            return
        path = parent


def _lock_spelling(root: str, locked_paths: list[str]) -> str:
    """root spelled the way the lock spells the same directory.

    A target reached another way, in another case or through a symbolic link,
    is then compared path by path, the same way lock wrote it. Directories are
    matched by (device, inode) and not by realpath, because two locked skills can
    be one directory under two names, and each keeps its own name.
    """
    # Keep this fast path case-sensitive. A different spelling on Windows must
    # reach the identity lookup below, or rescan treats every file as new.
    if any(
        path == root
        or path.startswith(root.rstrip(os.sep) + os.sep)
        or root.startswith(path.rstrip(os.sep) + os.sep)
        for path in locked_paths
    ):
        return root
    spellings: dict[tuple[int, int], str] = {}
    for path in sorted(locked_paths):
        for ancestor in _ancestors(path):
            identity = _identity(ancestor)
            if identity is None:
                continue
            # Two locked skills can be one directory; prefer the one that is not a link.
            known = spellings.get(identity)
            if known is None or (os.path.islink(known) and not os.path.islink(ancestor)):
                spellings[identity] = ancestor
    for ancestor in _ancestors(root):
        spelled = spellings.get(_identity(ancestor))
        if spelled is not None:
            return os.path.normpath(os.path.join(spelled, os.path.relpath(root, ancestor)))
    return root


def _new_findings(
    skills: list[Path],
    lock_file: Path,
    locked: dict,
    ignore: IgnoreFile | None,
    manifest_hashes: dict[Path, str],
) -> list[dict]:
    """Compare fingerprints within each skill, using the ignore file's own base for acceptance."""
    scanner = SkillScanner()
    exclude = _lock_identity(lock_file)
    findings = []
    for skill in skills:
        key = _skill_key(skill, lock_file)
        previous = locked.get(key, {})
        known = set(previous.get("findings", []))
        _, results = _scan_files(
            skill,
            scanner,
            exclude,
            previous=previous.get("files", {}),
            manifest_hashes=manifest_hashes,
        )
        for path, result in sorted(results.items()):
            if ignore is not None:
                try:
                    ignore.apply(result, skill / path)
                except ValueError as exc:  # Windows: no relative path across drives.
                    raise LockError(f"cannot apply {ignore.path} to {skill / path}: {exc}") from exc
            for finding in result.findings:
                fingerprint = finding_fingerprint(finding, path)
                if fingerprint not in known:
                    findings.append(
                        {
                            "skill": key,
                            "file": path,
                            "id": finding.rule_id,
                            "name": finding.name,
                            "severity": finding.severity.value,
                            "fingerprint": fingerprint,
                            "snippets": finding.snippets[:3],
                            "line_numbers": finding.line_numbers[:5],
                        }
                    )
    return findings


def verify(
    target: Path, lock_file: Path, *, rescan: bool = False, ignore: IgnoreFile | None = None
) -> dict:
    """Compare a saved MCP listing or the skills under target with lock_file, or return
    just the new findings in the skills in rescan mode.

    Only locked skills under target are compared, so verifying one skill of a
    locked folder does not report the others as missing.
    """
    locked = read_lock(lock_file)
    if "tools" in locked:
        if rescan:
            raise LockError(f"{lock_file} locks a tool listing; --rescan reads locked skills")
        return _compare_tools(locked["tools"], build_tool_lock(target)["tools"])
    lock_dir = os.path.dirname(os.path.abspath(lock_file))
    paths = {key: os.path.abspath(os.path.join(lock_dir, key)) for key in locked["skills"]}
    root = os.path.abspath(target)
    # abspath drops ".." as text, and the OS resolves it after following links.
    if _identity(root) != _identity(str(target)):
        raise LockError(f"{target} leads somewhere else once its links are followed")
    root = _lock_spelling(root, list(paths.values()))
    for key, path in paths.items():
        if _is_within(root, path) and os.path.normcase(root) != os.path.normcase(path):
            raise LockError(f"{target} is inside the locked skill {key}; verify {key} instead")
    in_target = {
        key: entry for key, entry in locked["skills"].items() if _is_within(paths[key], root)
    }
    manifest_hashes: dict[Path, str] = {}
    skills = []
    if os.path.isdir(root):
        skills = find_skills(Path(root), manifest_hashes=manifest_hashes if rescan else None)
    # A folder locked with --folder is one unit: it is hashed again as a whole, and
    # a SKILL.md inside it is part of it, not a new skill.
    folders = [
        Path(paths[key])
        for key, entry in in_target.items()
        if entry.get("folder") and os.path.isdir(paths[key])
    ]
    skills = [s for s in skills if not any(_is_within(str(s), str(f)) for f in folders)]
    skills = sorted(set(skills) | set(folders))
    if not skills and not in_target:
        if not target.exists():
            raise LockError(f"{target} not found")
        raise LockError(f"no skills found in {target}, and {lock_file} has none under it")
    if rescan:
        report = {
            "new_findings": _new_findings(skills, lock_file, in_target, ignore, manifest_hashes)
        }
    else:
        current = build_lock(skills, lock_file, frozenset(folders), allow_incomplete_domains=True)
        report = compare_locks({"skills": in_target}, current)
    report["skillshield_version"] = {
        "current": __version__,
        "locked": locked.get("skillshield_version"),
    }
    return report
