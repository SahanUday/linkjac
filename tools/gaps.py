#!/usr/bin/env python3
"""Gap-log and project tooling: new, recheck, check, status, update, map, site.

Dependency-free except `site`, which needs the `markdown` package.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAPS = ROOT / "gaps"
JOURNAL = ROOT / "journal"
PLAN = ROOT / "PLAN.md"
SCAN_DIRS = ["app", "parity", "plugins", "libraries"]
SCAN_EXT = {".jac", ".py", ".toml", ".sh", ".ts", ".tsx", ".js", ".json", ".md"}

KINDS = ["bug", "gap", "limitation", "docs", "ergonomics", "regression"]
SEVERITIES = ["blocker", "major", "minor", "nit"]
STATUSES = ["open", "worked-around", "resolved"]
AREAS = [
    "compiler", "diagnostics", "docs", "skills", "cli", "store", "auth", "transport",
    "jobs", "schedule", "files", "limits", "llm", "ui", "bundler", "port", "absorb",
    "arch", "toolchain", "test", "platform", "other",
]
REQUIRED_KEYS = ["id", "title", "kind", "severity", "status", "area", "milestone", "found", "neojac"]
SECTIONS = ["Symptom", "Repro", "Expected", "Workaround", "Cause"]
VERSION_KEYS = ["fixed-in", "introduced-in"]
VERSION = re.compile(r"\d+\.\d+\.\d+")
OUTCOMES = ["resolved", "still-open", "changed", "needs-human"]
RECHECK = re.compile(rf"^- (\d{{4}}-\d{{2}}-\d{{2}}) neojac (\S+?): ({'|'.join(OUTCOMES)})\.\s*(.*)$")
PARITY_RESULTS = [("original", "results.json"), ("port", "results-port.json")]
PLACEHOLDER = "_fill in_"
MARKER = re.compile(r"WORKAROUND\(([^)]*)\)")
GAP_ID = re.compile(r"GAP-\d{3,}")
SMELL = re.compile(
    r"\b(workaround|work-around|hack|for now|temporary|temporarily|fixme|xxx|kludge|"
    r"monkey-?patch|xfail|skipped?)\b",
    re.IGNORECASE,
)
HUMAN_MODE_SAID = "jac.toml names human_mode, which an AI agent never writes (CLAUDE.md rule 9)"


# ---------- reading ----------

class Gap:
    def __init__(self, path: Path):
        self.path = path
        text = path.read_text(encoding="utf-8")
        self.meta, self.body = split_front_matter(text)

    @property
    def id(self) -> str:
        return self.meta.get("id", "")

    def get(self, key: str) -> str:
        return self.meta.get(key, "")


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    meta: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
    return meta, text[end + 5:]


def load_gaps() -> list[Gap]:
    return [Gap(p) for p in sorted(GAPS.glob("GAP-*.md"))]


def section_text(body: str, name: str) -> str | None:
    match = re.search(rf"^## {name}\s*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    return match.group(1).strip() if match else None


def scanned_files() -> list[Path]:
    """The files that may carry a marker: the code folders, and every notes folder (the root's too)."""
    found: set[Path] = set()
    for name in SCAN_DIRS + ["notes"]:
        base = ROOT / name
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in SCAN_EXT or path.name == "README.md":
                continue
            if not set(path.relative_to(ROOT).parts) & {"node_modules", ".jac", "dist", "__pycache__"}:
                found.add(path)
    return sorted(found)


def is_note(path: Path) -> bool:
    return path.suffix == ".md" and "notes" in path.relative_to(ROOT).parts[:-1]


def note_paragraphs(lines: list[str]):
    """Yield (heading level above, heading text, number of the first line, lines) for each paragraph of a notes file."""
    level, heading, start, held, fence = 0, "", 0, [], False
    for number, line in enumerate(lines + [""], 1):
        fence ^= line.lstrip().startswith("```")
        title = None if fence else re.match(r"(#{1,6})\s+(.*)", line)
        if title or not line.strip():
            if held:
                yield level, heading, start, held
            held = []
            if title:
                level, heading = len(title.group(1)), title.group(2).strip()
            continue
        if not held:
            start = number
        held.append(line)


def smell_allowed() -> list[tuple[str, str]]:
    """The (path, phrase) lines of gaps/_smell-ok.txt: a line of that file that holds the phrase is no smell. `#` starts a comment line."""
    path = GAPS / "_smell-ok.txt"
    if not path.exists():
        return []
    rules = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "|" in line:
            where, phrase = line.split("|", 1)
            rules.append((where.strip(), phrase.strip()))
    return rules


def scan_code() -> tuple[dict[str, list[str]], list[str]]:
    """Return ({gap id: ['path:line', ...]}, smell warnings).

    A marker is any line that has one; in a notes file the line must also be under a `##` heading or one below it.
    """
    refs: dict[str, list[str]] = {}
    smells: list[str] = []
    allowed = smell_allowed()
    for path in scanned_files():
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        rel = path.relative_to(ROOT)
        counted: set[int] = set()  # line numbers of a notes file that belong to a marked paragraph
        if is_note(path):
            for level, _, start, held in note_paragraphs(lines):
                marks = [(number, found) for number, line in enumerate(held, start) if (found := MARKER.search(line))]
                if level >= 2 and marks:
                    counted.update(range(start, start + len(held)))
                    for number, found in marks:
                        for gap_id in GAP_ID.findall(found.group(1)):
                            refs.setdefault(gap_id, []).append(f"{rel}:{number}")
        for number, line in enumerate(lines, 1):
            if number in counted:
                continue
            found = MARKER.search(line)
            if found and not is_note(path):
                for gap_id in GAP_ID.findall(found.group(1)):
                    refs.setdefault(gap_id, []).append(f"{rel}:{number}")
            elif found:
                smells.append(f"{rel}:{number}: marker not counted (it must be under a `##` heading)")
            elif SMELL.search(line) and "gaps-ok" not in line and not any(
                    where == rel.as_posix() and phrase and phrase in line for where, phrase in allowed):
                smells.append(f"{rel}:{number}: {line.strip()[:90]}  (workaround-like text without a GAP marker)")
    return refs, smells



def noted_description(module: Path) -> str:
    """The first paragraph under `# <module>` in the module's notes annex, or "" when there is none."""
    base = ROOT / "app"
    inside = module.relative_to(base).with_suffix(".md")
    for notes in (module.parent / "notes" / inside.name, base / "notes" / inside, ROOT / "notes" / inside):
        if not notes.is_file():
            continue
        for level, _, _, held in note_paragraphs(notes.read_text(encoding="utf-8").splitlines()):
            if level == 1 and not MARKER.match(held[0]):
                return " ".join(line.strip() for line in held)
    return ""


def module_docs() -> list[tuple[str, str]]:
    """(path relative to app/, one-line description) for each Jac module: from its notes annex, else its docstring."""
    base = ROOT / "app"
    found: list[tuple[str, str]] = []
    if not base.is_dir():
        return found
    for path in sorted(base.rglob("*.jac")):
        parts = set(path.relative_to(base).parts)
        if parts & {".jac", "dist", "node_modules", "impl"} or path.name in ("archwire.jac",) \
                or path.name.endswith((".impl.jac", ".test.jac")):
            continue
        text = path.read_text(encoding="utf-8")
        match = re.match(r'\s*(?:#[^\n]*\n\s*)*"""(.*?)"""', text, re.DOTALL)
        doc = match.group(1).strip().splitlines()[0] if match and match.group(1).strip() else ""
        doc = noted_description(path) or doc
        found.append((str(path.relative_to(base)), doc))
    return found


def cmd_map(_: argparse.Namespace) -> int:
    modules = module_docs()
    for path, doc in modules:
        print(f"{path}: {doc or '(NO DOCSTRING)'}")
    if not modules:
        print("no modules yet")
    return 0

# ---------- checking ----------

def validate_gap(gap: Gap, strict: bool) -> list[str]:
    errors: list[str] = []
    name = gap.path.name
    for key in REQUIRED_KEYS:
        if not gap.get(key):
            errors.append(f"{name}: missing `{key}`")
    if gap.id and not name.startswith(gap.id + "-"):
        errors.append(f"{name}: file name must start with `{gap.id}-`")
    for key, allowed in (("kind", KINDS), ("severity", SEVERITIES), ("status", STATUSES), ("area", AREAS)):
        if gap.get(key) and gap.get(key) not in allowed:
            errors.append(f"{name}: `{key}` must be one of {', '.join(allowed)}")
    if gap.get("found") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", gap.get("found")):
        errors.append(f"{name}: `found` must be YYYY-MM-DD")
    for key in VERSION_KEYS:
        if gap.get(key) and not VERSION.fullmatch(gap.get(key)):
            errors.append(f"{name}: `{key}` must be a version such as 0.4.0")
    if not strict:
        return errors
    if gap.get("status") == "resolved" and not gap.get("fixed-in"):
        errors.append(f"{name}: status resolved needs `fixed-in`")
    if gap.get("kind") == "regression" and not gap.get("introduced-in"):
        errors.append(f"{name}: kind regression needs `introduced-in`")
    for title in SECTIONS:
        text = section_text(gap.body, title)
        if text is None:
            errors.append(f"{name}: missing section `## {title}`")
        elif not text or PLACEHOLDER in text:
            errors.append(f"{name}: section `## {title}` is empty or still a placeholder")
    repro = section_text(gap.body, "Repro") or ""
    if "```" not in repro:
        errors.append(f"{name}: `## Repro` needs a fenced block with the exact commands or file")
    cause = section_text(gap.body, "Cause") or ""
    if cause and not re.match(r"(Unknown|Guess)", cause):
        errors.append(f"{name}: `## Cause` must start with `Unknown` or `Guess:` (no source access)")
    return errors


def human_mode_places() -> list[tuple[str, int]]:
    """(path, line number) wherever a tracked jac.toml names human_mode outside a comment."""
    try:
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    places = []
    for name in listed.split("\0"):
        path = ROOT / name
        if path.name != "jac.toml" or not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if re.search(r"\bhuman_mode\b", line.split("#", 1)[0]):
                places.append((name, number))
    return places


def check_all(strict: bool = True) -> tuple[list[str], list[str]]:
    gaps = load_gaps()
    refs, smells = scan_code()
    errors: list[str] = []
    seen: dict[str, str] = {}
    for gap in gaps:
        errors += validate_gap(gap, strict)
        if gap.id in seen:
            errors.append(f"{gap.path.name}: duplicate id {gap.id} (also {seen[gap.id]})")
        seen[gap.id] = gap.path.name
    known = set(seen)
    for gap_id, places in refs.items():
        if gap_id not in known:
            errors.append(f"{places[0]}: WORKAROUND({gap_id}) has no gap file")
    for gap in gaps:
        has_marker = gap.id in refs
        if gap.get("status") == "worked-around" and not has_marker:
            errors.append(f"{gap.path.name}: status worked-around but no WORKAROUND({gap.id}) in the code or the notes")
        if gap.get("status") == "open" and has_marker:
            errors.append(f"{gap.path.name}: code has WORKAROUND({gap.id}); set status to worked-around")
        if gap.get("status") == "resolved" and has_marker:
            errors.append(f"{gap.path.name}: resolved, but WORKAROUND({gap.id}) is still in {refs[gap.id][0]}")
    warnings = [f"{path}:{number}: {HUMAN_MODE_SAID}" for path, number in human_mode_places()]  # first: --quiet cuts the list
    warnings += smells
    warnings += [f"app/{p}: module has no one-line description (the map needs a docstring or a notes annex)" for p, d in module_docs() if not d]
    return errors, warnings


def hook_input() -> dict:
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def cmd_check(args: argparse.Namespace) -> int:
    if args.hook_edit:
        data = hook_input()
        path = Path((data.get("tool_input") or {}).get("file_path", ""))
        errors: list[str] = []
        if path.parent.resolve() == GAPS.resolve() and path.name.startswith("GAP-") and path.exists():
            errors += validate_gap(Gap(path), strict=False)
        elif path.exists() and path.suffix in SCAN_EXT:
            known = {g.id for g in load_gaps()}
            for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                found = MARKER.search(line)
                for gap_id in GAP_ID.findall(found.group(1)) if found else []:
                    if gap_id not in known:
                        errors.append(f"{path.name}:{line_no}: WORKAROUND({gap_id}) has no gap file yet; run `python3 tools/gaps.py new`")
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 2
        return 0
    if args.hook_stop:
        if hook_input().get("stop_hook_active"):
            return 0
        errors, _ = check_all()
        if errors:
            print("Gap log is not clean. Fix before stopping:\n" + "\n".join(errors[:15]), file=sys.stderr)
            return 2
        return 0
    errors, warnings = check_all()
    for line in errors:
        print(f"error: {line}")
    for line in warnings[: 5 if args.quiet else 40]:
        print(f"warn:  {line}")
    if os.environ.get("GITHUB_ACTIONS") == "true":  # a line of a green log goes unseen; an annotation is shown on the run
        for path, number in human_mode_places():
            print(f"::warning file={path},line={number}::{HUMAN_MODE_SAID}")
    if not args.quiet or errors:
        print(f"{len(load_gaps())} gaps, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


# ---------- plan and journal ----------

def read_plan() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    if not PLAN.exists():
        return rows
    for line in PLAN.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and re.fullmatch(r"M\d+", cells[0]):
            rows.append({"id": cells[0], "name": cells[1], "status": cells[2].lower(), "done": cells[3]})
        elif rows and not line.startswith("|"):
            break  # the milestone table is the first one; later tables name milestones too
    return rows


def read_queue() -> str:
    """The "Queued ..." section of PLAN.md as markdown: what is planned next, in order."""
    if not PLAN.exists():
        return ""
    lines: list[str] = []
    inside = False
    for line in PLAN.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            if inside and not line.startswith("####"):
                break
            if line.lstrip("#").strip().startswith("Queued"):
                inside = True
                line = "## " + line.lstrip("#").strip()
        if inside:
            lines.append(line)
    return "\n".join(lines)


def is_closed(status: str) -> bool:
    """Whether a milestone's status, which may carry a note, says no more work is planned on it."""
    return status.startswith(("done", "closed", "skipped"))


def current_milestone(rows: list[dict[str, str]]) -> dict[str, str] | None:
    for wanted in ("doing", "todo"):
        for row in rows:
            if row["status"] == wanted:
                return row
    return None


def journal_files() -> list[Path]:
    return sorted(JOURNAL.glob("????-??-??.md"), reverse=True)


def open_counts(gaps: list[Gap]) -> dict[str, int]:
    counts = {s: 0 for s in SEVERITIES}
    for gap in gaps:
        if gap.get("status") != "resolved" and gap.get("severity") in counts:
            counts[gap.get("severity")] += 1
    return counts


def cmd_status(args: argparse.Namespace) -> int:
    rows, gaps = read_plan(), load_gaps()
    done = sum(is_closed(r["status"]) for r in rows)
    now = current_milestone(rows)
    counts = open_counts(gaps)
    print("== linkjac status ==")
    if now:
        print(f"Now: {now['id']} {now['name']} [{now['status']}]  ({done}/{len(rows)} milestones done)")
        print(f"Done when: {now['done']}")
    print("Gaps not resolved: " + ", ".join(f"{n} {s}" for s, n in counts.items()) + f" (total {len(gaps)})")
    by_status = ", ".join(f"{sum(g.get('status') == s for g in gaps)} {s}" for s in STATUSES)
    regressions = [g for g in gaps if g.get("kind") == "regression"]
    unresolved = sum(g.get("status") != "resolved" for g in regressions)
    print(f"Gaps by status: {by_status}. Regressions: {len(regressions)} ({unresolved} not resolved)")
    recent = sorted(gaps, key=lambda g: g.id)[-3:]
    for gap in recent:
        print(f"  {gap.id} [{gap.get('severity')}/{gap.get('status')}] {gap.get('title')}")
    modules = module_docs()
    if modules:
        print(f"Modules ({len(modules)}; `python3 tools/gaps.py map`):")
        for path, doc in modules[:40]:
            print(f"  {path}: {doc or '(NO DOCSTRING)'}")
        if len(modules) > 40:
            print(f"  ... {len(modules) - 40} more")
    files = journal_files()
    if files:
        print(f"Last journal: {files[0].name}")
        if not args.brief:
            print(files[0].read_text(encoding="utf-8")[:600])
    print("Reminder: before writing new code, find existing (/find-existing). Log every gap at once (/log-gap). Rules: CLAUDE.md.")
    return 0


def parity_lines() -> list[str]:
    """One line per target from its own results file: what passed there, and nothing about how it compares."""
    lines = []
    for target, name in PARITY_RESULTS:
        try:
            data = json.loads((ROOT / "parity" / name).read_text(encoding="utf-8"))
            said = f"{data['passed']}/{data['total']} checks pass"
        except FileNotFoundError:
            said = "no results file"
        except (OSError, ValueError, KeyError, TypeError):
            said = "results file not readable"
        lines.append(f"**Parity, {target}:** {said} (`parity/{name}`).")
    return lines


def cmd_update(_: argparse.Namespace) -> int:
    rows, gaps = read_plan(), load_gaps()
    today = dt.date.today().isoformat()
    week = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    now = current_milestone(rows)
    done = [f"{r['id']} {r['name']}" for r in rows if is_closed(r["status"])]
    new_today = [g for g in gaps if g.get("found") == today]
    new_week = [g for g in gaps if g.get("found") >= week]
    counts = open_counts(gaps)
    out = [f"## Dogfooding update, {today}", ""]
    out.append(f"**Progress:** {len(done)}/{len(rows)} milestones closed. Now: {now['id'] + ' ' + now['name'] if now else 'finished'}.")
    out += parity_lines()
    out.append(f"**Gaps:** {len(gaps)} recorded ({len(new_today)} today, {len(new_week)} this week). Not resolved: "
               + ", ".join(f"{n} {s}" for s, n in counts.items()) + ".")
    if new_today:
        out += ["", "**New today:**"] + [f"- {g.id} ({g.get('severity')}): {g.get('title')}" for g in new_today]
    files = journal_files()
    if files:
        match = re.search(r"\*\*Next:\*\*\s*(.+)", files[0].read_text(encoding="utf-8"))
        if match:
            out += ["", f"**Next:** {match.group(1).strip()}"]
    print("\n".join(out))
    return 0


# ---------- new ----------

def neojac_version() -> str:
    try:
        text = subprocess.run(["neojac", "--version"], capture_output=True, text=True, timeout=20).stdout
        match = re.search(r"neojac\s+(\S+)", text)
        return match.group(1) if match else (text.strip() or "unknown")
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def cmd_new(args: argparse.Namespace) -> int:
    ids = [int(m.group(0)[4:]) for g in GAPS.glob("GAP-*.md") if (m := GAP_ID.match(g.name))]
    gap_id = f"GAP-{max(ids, default=0) + 1:03d}"
    slug = "-".join(re.sub(r"[^a-z0-9 ]", "", args.title.lower()).split()[:6]) or "gap"
    template = (GAPS / "_TEMPLATE.md").read_text(encoding="utf-8")
    values = {
        "id": gap_id, "title": args.title, "kind": args.kind, "severity": args.severity,
        "status": "open", "area": args.area, "milestone": args.milestone,
        "found": dt.date.today().isoformat(), "neojac": neojac_version(),
    }
    for key, value in values.items():
        template = re.sub(rf"^{key}:.*$", f"{key}: {value}", template, count=1, flags=re.MULTILINE)
    template = template.replace("GAP-000", gap_id)
    path = GAPS / f"{gap_id}-{slug}.md"
    path.write_text(template, encoding="utf-8")
    print(path.relative_to(ROOT))
    return 0


# ---------- recheck ----------

def set_front(text: str, key: str, value: str) -> str:
    """`text` with a front matter key set; a key it lacks is added at the end of the front matter."""
    end = text.find("\n---\n", 4)
    head, rest = text[:end], text[end:]
    head, found = re.subn(rf"^{key}:.*$", lambda _: f"{key}: {value}", head, count=1, flags=re.MULTILINE)
    return (head if found else f"{head}\n{key}: {value}") + rest


def add_recheck(text: str, line: str) -> str:
    """`text` with `line` as the last entry of `## Rechecks`, a section made at the end on first use."""
    section = re.search(r"^## Rechecks[ \t]*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    if not section:
        return f"{text.rstrip()}\n\n## Rechecks\n{line}\n"
    kept = text[: section.end()].rstrip()
    after = text[section.end():]
    return f"{kept}\n{line}\n" + (f"\n{after}" if after else "")


def rechecks(gap: Gap) -> list[tuple[str, str, str, str]]:
    """(date, version, outcome, note) for each line of a gap's rechecks."""
    lines = (section_text(gap.body, "Rechecks") or "").splitlines()
    return [m.groups() for line in lines if (m := RECHECK.match(line.strip()))]


PENDING = "[pending removal]"


def pending_removal(gap: Gap) -> str:
    """The version a gap's last recheck found resolved while its workaround was still in the code, else ''."""
    last = rechecks(gap)[-1:]
    return last[0][1] if last and last[0][2] == "resolved" and last[0][3].startswith(PENDING) else ""


def cmd_recheck(args: argparse.Namespace) -> int:
    found = [g for g in load_gaps() if g.id == args.gap]
    if not found:
        sys.exit(f"no gap {args.gap}")
    if not VERSION.fullmatch(args.version):
        sys.exit("the version must be such as 0.5.7")
    note = " ".join(args.note.split())
    if not note:
        sys.exit("--note must say what was seen")
    if args.pending and args.outcome != "resolved":
        sys.exit("--pending goes with the outcome resolved")
    if args.pending and args.gap not in scan_code()[0]:
        sys.exit(f"no WORKAROUND({args.gap}) is in the code: record plain `resolved`")
    if args.pending:
        note = f"{PENDING} {note}"
    path = found[0].path
    text = path.read_text(encoding="utf-8")
    if args.outcome == "resolved" and not args.pending:
        text = set_front(set_front(text, "status", "resolved"), "fixed-in", args.version)
    line = f"- {dt.date.today().isoformat()} neojac {args.version}: {args.outcome}. {note}"
    path.write_text(add_recheck(text, line), encoding="utf-8")
    print(f"{args.gap}: {args.outcome}{' (pending removal)' if args.pending else ''} on {args.version}")
    if args.outcome == "resolved" and not args.pending and args.gap in scan_code()[0]:
        print(f"note: WORKAROUND({args.gap}) is still in {', '.join(scan_code()[0][args.gap])}; `check` fails until it is removed")
    if args.outcome == "changed":
        print("note: edit the gap's Symptom and Cause to what happens now")
    return 0


# ---------- site ----------

STYLE = """
:root{--bg:#fbfaf7;--card:#fff;--ink:#1d2433;--muted:#5b6475;--line:#e6e2d8;--accent:#0b7a75;--accent-bg:#e4f3f1;
--red:#9b2c2c;--red-bg:#fbe9e7;--amber:#7a5200;--amber-bg:#fff1cf;--green:#276749;--green-bg:#e3f4e9;--gray-bg:#eeece6}
@media (prefers-color-scheme:dark){:root{--bg:#14171f;--card:#1b1f2a;--ink:#e8eaf0;--muted:#a3abbb;--line:#2b3140;--accent:#5fd3c8;
--accent-bg:#17302e;--red:#ffb4a8;--red-bg:#3a1f1c;--amber:#f5d27a;--amber-bg:#3a2f12;--green:#8fd6a9;--green-bg:#17301f;--gray-bg:#262b38}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent)}
header{border-bottom:1px solid var(--line);background:var(--card)}
header div,main{max-width:980px;margin:0 auto;padding:0 24px}
header div{display:flex;gap:28px;align-items:center;height:60px}
header b{font-size:19px;margin-right:auto}
header a{text-decoration:none;color:var(--muted);font-weight:500}
header a.on{color:var(--ink);border-bottom:2px solid var(--accent);padding-bottom:4px}
main{padding-top:36px;padding-bottom:80px}
h1{font-size:34px;line-height:1.2;margin:0 0 8px}
h2{font-size:22px;margin:40px 0 12px}
p.lead{color:var(--muted);font-size:19px;margin:0 0 28px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:24px 0}
.tile{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.tile b{display:block;font-size:30px;line-height:1.1}
.tile span{color:var(--muted);font-size:15px}
.badge{display:inline-block;padding:1px 10px;border-radius:999px;font-size:14px;font-weight:600;background:var(--gray-bg);color:var(--muted);white-space:nowrap}
.badge.blocker{background:var(--red-bg);color:var(--red)}
.badge.major{background:var(--amber-bg);color:var(--amber)}
.badge.resolved,.badge.done{background:var(--green-bg);color:var(--green)}
.badge.worked-around,.badge.doing{background:var(--accent-bg);color:var(--accent)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
th,td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top;font-size:16px}
th{font-size:14px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.04em}
tr:last-child td{border-bottom:0}
td a{font-weight:600;text-decoration:none;white-space:nowrap}
.bar{height:10px;background:var(--gray-bg);border-radius:6px;overflow:hidden;margin:6px 0 4px}
.bar i{display:block;height:100%;background:var(--accent)}
.filters{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}
.filters select,.filters input{font:inherit;font-size:15px;padding:7px 10px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}
.meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:20px 0}
.meta small{display:block;color:var(--muted);font-size:13px;text-transform:uppercase;letter-spacing:.05em}
pre{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;overflow-x:auto;font-size:14.5px;line-height:1.5}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.92em}
:not(pre)>code{background:var(--gray-bg);padding:1px 6px;border-radius:6px}
article{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:6px 24px 12px;margin:14px 0}
.muted{color:var(--muted)}
article h1{font-size:22px;margin:18px 0 8px}
header div{flex-wrap:wrap;height:auto;min-height:60px}
.toggle{align-self:center;color:var(--muted);font-size:15px}
.timeline{list-style:none;margin:0;padding:0 0 0 18px;border-left:2px solid var(--line)}
.timeline li{position:relative;padding:0 0 14px}
.timeline li::before{content:"";position:absolute;left:-24px;top:9px;width:10px;height:10px;border-radius:50%;background:var(--accent)}
"""

FILTER_JS = """
const rows=[...document.querySelectorAll('tbody tr')];
const controls=[...document.querySelectorAll('[data-filter]')];
const withResolved=document.getElementById('resolved');
function apply(){
  const q=document.getElementById('q').value.toLowerCase();
  let shown=0;
  const asked=controls.some(c=>c.dataset.filter==='status'&&c.value==='resolved');
  rows.forEach(r=>{
    const ok=(withResolved.checked||asked||r.dataset.status!=='resolved')&&controls.every(c=>!c.value||r.dataset[c.dataset.filter]===c.value)&&(!q||r.textContent.toLowerCase().includes(q));
    r.hidden=!ok;if(ok)shown++;
  });
  document.getElementById('count').textContent=shown+' of '+rows.length+' shown';
}
controls.forEach(c=>c.addEventListener('change',apply));
withResolved.addEventListener('change',apply);
document.getElementById('q').addEventListener('input',apply);apply();
"""


def render_markdown(text: str) -> str:
    try:
        import markdown
    except ImportError:
        sys.exit("site needs the `markdown` package: uv run --with markdown python tools/gaps.py site")
    return markdown.markdown(text, extensions=["fenced_code", "tables", "sane_lists"])


def badge(value: str, kind: str = "") -> str:
    return f'<span class="badge {html.escape(kind or value)}">{html.escape(value)}</span>'


def page(title: str, body: str, active: str, root: str = "") -> str:
    nav = [("index.html", "Overview"), ("gaps.html", "Gaps"), ("resolved.html", "Resolved"), ("upgrades.html", "Upgrades"),
           ("plan.html", "Plan"), ("structure.html", "Structure"), ("journal.html", "Journal")]
    links = "".join(
        f'<a href="{root}{href}"{" class=on" if href == active else ""}>{label}</a>' for href, label in nav
    )
    return (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{html.escape(title)}</title><style>{STYLE}</style></head><body>"
        f'<header><div><b>linkjac · neojac dogfooding</b>{links}</div></header><main>{body}</main></body></html>'
    )


def version_order(version: str) -> tuple:
    """A sort key that puts versions in number order, and what is no version before them all."""
    return (1, tuple(int(n) for n in version.split("."))) if VERSION.fullmatch(version) else (0, (version,))


def table(headings: list[str], rows: list[str]) -> str:
    head = "".join(f"<th>{h}</th>" for h in headings)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def gap_links(gaps: list[Gap]) -> str:
    if not gaps:
        return '<p class="muted">None.</p>'
    items = "".join(f'<li><a href="gaps/{g.id}.html">{g.id}</a> {html.escape(g.get("title"))}</li>' for g in gaps)
    return f"<ul>{items}</ul>"


def versions_table(gaps: list[Gap]) -> str:
    seen = {g.get(key) for g in gaps for key in ["neojac"] + VERSION_KEYS} - {""}
    rows = [
        f"<tr><td>{html.escape(v)}</td><td>{sum(g.get('neojac') == v for g in gaps)}</td>"
        f"<td>{sum(g.get('fixed-in') == v for g in gaps)}</td>"
        f"<td>{sum(g.get('introduced-in') == v and g.get('kind') == 'regression' for g in gaps)}</td></tr>"
        for v in sorted(seen, key=version_order, reverse=True)
    ]
    return table(["neojac", "Gaps found on it", "Resolved by it", "Regressions introduced by it"], rows) if rows else ""


def resolved_page(gaps: list[Gap]) -> str:
    done = [g for g in gaps if g.get("status") == "resolved"]
    body = "<h1>Resolved</h1>"
    for version in sorted({g.get("fixed-in") for g in done}, key=version_order, reverse=True):
        rows = []
        for g in (g for g in done if g.get("fixed-in") == version):
            history = rechecks(g)
            note = history[-1][3] if history else ""
            rows.append(
                f'<tr><td><a href="gaps/{g.id}.html">{g.id}</a></td><td>{html.escape(g.get("title"))}</td>'
                f'<td>{badge(g.get("severity"))}</td><td>{html.escape(g.get("neojac"))}</td>'
                f"<td>{html.escape(version)}</td><td>{html.escape(note)}</td></tr>"
            )
        body += f"<h2>Fixed in {html.escape(version or 'an unnamed version')}</h2>"
        body += table(["ID", "Gap", "Severity", "Found in", "Fixed in", "Last recheck"], rows)
    waiting = [g for g in gaps if g.get("status") != "resolved" and pending_removal(g)]
    if waiting:
        body += "<h2>Resolved, with the workaround still in the code</h2>"
        body += table(["ID", "Gap", "Severity", "Found in", "Resolved on", "Last recheck"], [
            f'<tr><td><a href="gaps/{g.id}.html">{g.id}</a></td><td>{html.escape(g.get("title"))}</td>'
            f'<td>{badge(g.get("severity"))}</td><td>{html.escape(g.get("neojac"))}</td>'
            f"<td>{html.escape(pending_removal(g))}</td><td>{html.escape(rechecks(g)[-1][3])}</td></tr>" for g in waiting])
    return body if done or waiting else body + '<p class="muted">No gap is resolved yet.</p>'


def upgrades_page(gaps: list[Gap]) -> str:
    """One section for each version change that has a result.md; only files that are tracked are read."""
    bumps = []
    base = ROOT / "bump"
    for folder in base.iterdir() if base.is_dir() else []:
        named = re.fullmatch(rf"({VERSION.pattern})-({VERSION.pattern})", folder.name)
        if named and (folder / "result.md").is_file():
            bumps.append((version_order(named[2]), version_order(named[1]), named[1], named[2], folder))
    body = "<h1>Upgrades</h1>"
    for _, _, old, new, folder in sorted(bumps, reverse=True):
        body += f"<h2>neojac {old} to {new}</h2>"
        for name in ("summary.md", "result.md", "first-contact.md", "adopt.md"):
            if (folder / name).is_file():
                body += f"<article>{render_markdown((folder / name).read_text(encoding='utf-8'))}</article>"
        changed = [g for g in gaps if [r[2] for r in rechecks(g) if r[1] == new][-1:] == ["changed"]]
        for title, listed in (
            (f"Resolved by {new}", [g for g in gaps if g.get("fixed-in") == new]),
            (f"Regressions introduced by {new}",
             [g for g in gaps if g.get("introduced-in") == new and g.get("kind") == "regression"]),
            (f"Resolved on {new}, workaround still in the code",
             [g for g in gaps if g.get("status") != "resolved" and pending_removal(g) == new]),
            ("Changed, by the last recheck", changed),
        ):
            body += f"<h3>{title}</h3>{gap_links(listed)}"
    return body if bumps else body + '<p class="muted">No version change has a result yet.</p>'


def timeline(gap: Gap) -> str:
    entries = "".join(
        f"<li><b>neojac {html.escape(version)}</b> {badge(outcome)} <span class=muted>{date}</span>"
        f"<br>{html.escape(note)}</li>"
        for date, version, outcome, note in rechecks(gap)
    )
    return f'<h2>Rechecks</h2><ol class="timeline">{entries}</ol>' if entries else ""


def without_rechecks(body: str) -> str:
    """A gap's text without the section the timeline shows."""
    return re.sub(r"^## Rechecks[ \t]*$.*?(?=^## |\Z)", "", body, flags=re.MULTILINE | re.DOTALL)


def build_site(out: Path) -> None:
    gaps = sorted(load_gaps(), key=lambda g: g.id)
    refs, _ = scan_code()
    rows = read_plan()
    counts = open_counts(gaps)
    (out / "gaps").mkdir(parents=True, exist_ok=True)

    # overview
    done = sum(is_closed(r["status"]) for r in rows)
    pct = int(100 * done / len(rows)) if rows else 0
    now = current_milestone(rows)
    tiles = "".join(f'<div class="tile"><b>{n}</b><span>{s} not resolved</span></div>' for s, n in counts.items())
    latest = ""
    for path in journal_files()[:3]:
        latest += f"<article>{render_markdown(path.read_text(encoding='utf-8'))}</article>"
    top = [g for g in gaps if g.get("status") != "resolved" and g.get("severity") in ("blocker", "major")]
    top_rows = "".join(
        f'<tr><td><a href="gaps/{g.id}.html">{g.id}</a></td><td>{html.escape(g.get("title"))}</td>'
        f'<td>{badge(g.get("severity"))}</td><td>{badge(g.get("status"))}</td></tr>'
        for g in top[:8]
    )
    body = (
        "<h1>What neojac could not do (yet)</h1>"
        '<p class="lead">Rebuilding linkding in Jac with neojac, and recording every gap we hit on the way.</p>'
        f'<div class="tiles"><div class="tile"><b>{len(gaps)}</b><span>gaps recorded</span></div>{tiles}</div>'
        f'<h2>Progress</h2><div class="bar"><i style="width:{pct}%"></i></div>'
        f'<p class="muted">{done} of {len(rows)} milestones done'
        + (f" · now: {html.escape(now['id'] + ' ' + now['name'])}" if now else "") + "</p>"
        + (f"<h2>Versions</h2>{versions_table(gaps)}" if gaps else "")
        + ("<h2>Blockers and major gaps</h2><table><thead><tr><th>ID</th><th>Gap</th><th>Severity</th><th>Status</th></tr></thead>"
           f"<tbody>{top_rows}</tbody></table>" if top_rows else "")
        + ("<h2>Latest journal</h2>" + latest if latest else "")
    )
    (out / "index.html").write_text(page("Overview", body, "index.html"), encoding="utf-8")

    # gap list
    def options(values: list[str], label: str, key: str) -> str:
        opts = "".join(f'<option value="{v}">{v}</option>' for v in values)
        return f'<select data-filter="{key}"><option value="">{label}</option>{opts}</select>'

    table_rows = "".join(
        f'<tr data-severity="{g.get("severity")}" data-status="{g.get("status")}" data-kind="{g.get("kind")}" '
        f'data-area="{g.get("area")}"><td><a href="gaps/{g.id}.html">{g.id}</a></td>'
        f'<td>{html.escape(g.get("title"))}</td><td>{badge(g.get("severity"))}</td>'
        f'<td>{badge(g.get("status"))}</td><td>{html.escape(g.get("kind"))}</td>'
        f'<td>{html.escape(g.get("area"))}</td><td>{html.escape(g.get("milestone"))}</td></tr>'
        for g in gaps
    )
    body = (
        "<h1>Gaps</h1>"
        f'<div class="filters"><input id="q" placeholder="Search" aria-label="Search gaps">'
        f'{options(SEVERITIES, "Any severity", "severity")}{options(STATUSES, "Any status", "status")}'
        f'{options(KINDS, "Any kind", "kind")}{options(AREAS, "Any area", "area")}'
        '<label class="toggle"><input type="checkbox" id="resolved"> show resolved</label>'
        '<span id="count" class="muted" style="align-self:center"></span></div>'
        "<table><thead><tr><th>ID</th><th>Gap</th><th>Severity</th><th>Status</th><th>Kind</th><th>Area</th><th>Step</th></tr></thead>"
        f"<tbody>{table_rows}</tbody></table><script>{FILTER_JS}</script>"
    )
    (out / "gaps.html").write_text(page("Gaps", body, "gaps.html"), encoding="utf-8")

    (out / "resolved.html").write_text(page("Resolved", resolved_page(gaps), "resolved.html"), encoding="utf-8")
    (out / "upgrades.html").write_text(page("Upgrades", upgrades_page(gaps), "upgrades.html"), encoding="utf-8")

    # gap pages
    for g in gaps:
        fields = [("Kind", g.get("kind")), ("Area", g.get("area")), ("Milestone", g.get("milestone")),
                  ("Found", g.get("found")), ("neojac", g.get("neojac")), ("Introduced in", g.get("introduced-in")),
                  ("Fixed in", g.get("fixed-in")), ("Command", g.get("command")),
                  ("Diagnostic", g.get("code"))]
        meta = "".join(f"<div><small>{k}</small>{html.escape(v)}</div>" for k, v in fields if v)
        where = ""
        if refs.get(g.id):
            items = "".join(f"<li><code>{html.escape(p)}</code></li>" for p in refs[g.id])
            where = f"<h2>Workaround in code</h2><ul>{items}</ul>"
        body = (
            f'<p class="muted"><a href="../gaps.html">← All gaps</a></p>'
            f"<h1>{html.escape(g.get('title'))}</h1>"
            f"<p>{html.escape(g.id)} · {badge(g.get('severity'))} {badge(g.get('status'))}</p>"
            f'<div class="meta">{meta}</div>{render_markdown(without_rechecks(g.body) if rechecks(g) else g.body)}'
            f"{timeline(g)}{where}"
        )
        (out / "gaps" / f"{g.id}.html").write_text(page(g.id, body, "gaps.html", "../"), encoding="utf-8")

    # plan
    plan_rows = "".join(
        f'<tr><td>{r["id"]}</td><td>{html.escape(r["name"])}</td><td>{badge(r["status"])}</td><td>{html.escape(r["done"])}</td></tr>'
        for r in rows
    )
    body = ("<h1>Plan</h1><table><thead><tr><th></th><th>Milestone</th><th>Status</th><th>Done when</th></tr></thead>"
            f"<tbody>{plan_rows}</tbody></table>")
    queue = read_queue()
    if queue:
        body += render_markdown(queue)
    (out / "plan.html").write_text(page("Plan", body, "plan.html"), encoding="utf-8")

    # structure: module map and architecture picture
    modules = module_docs()
    mod_rows = "".join(
        f"<tr><td><code>{html.escape(p)}</code></td><td>{html.escape(d) if d else '<span class=muted>no docstring</span>'}</td></tr>"
        for p, d in modules
    )
    arch = ROOT / "arch.svg"
    picture = ""
    if arch.exists():
        (out / "arch.svg").write_text(arch.read_text(encoding="utf-8"), encoding="utf-8")
        picture = '<h2>Architecture</h2><p class="muted">Drawn by <code>neojac arch</code> from archwire.jac.</p><img src="arch.svg" alt="Layers and wires of the project" style="max-width:100%;background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px">'
    body = (
        "<h1>Structure</h1>" + picture
        + "<h2>Modules</h2>"
        + ("<table><thead><tr><th>Module</th><th>What it is for</th></tr></thead>"
           f"<tbody>{mod_rows}</tbody></table>" if mod_rows else '<p class="muted">No modules yet.</p>')
    )
    (out / "structure.html").write_text(page("Structure", body, "structure.html"), encoding="utf-8")

    # journal
    entries = "".join(f"<article>{render_markdown(p.read_text(encoding='utf-8'))}</article>" for p in journal_files())
    body = "<h1>Journal</h1>" + (entries or '<p class="muted">No entries yet.</p>')
    (out / "journal.html").write_text(page("Journal", body, "journal.html"), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")


def cmd_site(args: argparse.Namespace) -> int:
    out = Path(args.out)
    build_site(out)
    print(f"site written to {out}/index.html")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", help="create the next gap file from the template")
    new.add_argument("title")
    new.add_argument("--kind", choices=KINDS, default="bug")
    new.add_argument("--severity", choices=SEVERITIES, default="minor")
    new.add_argument("--area", choices=AREAS, default="other")
    new.add_argument("--milestone", default="M0")
    new.set_defaults(func=cmd_new)

    recheck = sub.add_parser("recheck", help="record what re-running a gap on a version showed")
    recheck.add_argument("gap")
    recheck.add_argument("version")
    recheck.add_argument("outcome", choices=OUTCOMES)
    recheck.add_argument("--note", required=True)
    recheck.add_argument("--pending", action="store_true",
                         help="resolved, but the gap's workaround is still in the code: status stays, the site says so")
    recheck.set_defaults(func=cmd_recheck)

    check = sub.add_parser("check", help="validate gaps and WORKAROUND markers")
    check.add_argument("--quiet", action="store_true")
    check.add_argument("--hook-edit", action="store_true")
    check.add_argument("--hook-stop", action="store_true")
    check.set_defaults(func=cmd_check)

    status = sub.add_parser("status", help="short state of the project")
    status.add_argument("--brief", action="store_true")
    status.set_defaults(func=cmd_status)

    sub.add_parser("update", help="team update in markdown").set_defaults(func=cmd_update)
    sub.add_parser("map", help="one line per Jac module: path and purpose").set_defaults(func=cmd_map)

    site = sub.add_parser("site", help="build the static site")
    site.add_argument("--out", default="site")
    site.set_defaults(func=cmd_site)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
