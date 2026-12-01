#!/usr/bin/env python3
"""bump: snapshot, diff and impact of a neojac version change, from the docs alone.

Subcommands:
  doctor                         what neojac is installed and whether it follows releases
  snapshot <version> [--docs D]  record the docs of the installed neojac
  diff <from> <to>               what changed between two snapshots
  impact <from> <to>             which of the project's files the changes touch
  list                           snapshots on disk
  selftest                       run snapshot, diff and impact on a tiny made-up docs tree

Reads the pages `neojac docs --path` names, never neojac's source. Plain Python 3.10+.
"""
from __future__ import annotations

import argparse
import contextlib
import difflib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

SNAP_DIR = Path("bump/snapshots")
CACHE_DIR = Path(".bump-cache")
FENCE = re.compile(r"^\s*(```|~~~)")
CODE = re.compile(r"\b([EW]\d{3,4})\b")
SKIP_DIRS = {".git", ".jac", "node_modules", ".bump-cache", "bump", "reference", "__pycache__"}
SCAN_EXT = {".jac", ".toml", ".md", ".py", ".sh", ".json", ".yml", ".yaml"}
AREAS = ("commands", "jac_toml", "lint", "env", "plugins", "skills", "diagnostics", "pages")
RELEASE_NOTES = re.compile(r"changelog|release|whats-new|news|migration|upgrad", re.IGNORECASE)


def sha(text: str) -> str:
    """Short digest of a text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]


def docs_root(path: Path) -> Path:
    """The directory holding nav.json, given the docs directory or its parent."""
    for cand in (path, path / "docs"):
        if (cand / "nav.json").is_file() or (cand / "start").is_dir():
            return cand
    raise SystemExit(f"no docs found under {path}")


def front(text: str) -> tuple[dict[str, str], str]:
    """Front matter keys and the body of a page."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    meta = {}
    for line in text[3:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[end + 4:]


def split_row(line: str) -> list[str]:
    """Cells of a table row; a pipe inside backticks does not split."""
    cells, cur, code = [], [], False
    for ch in line.strip().strip("|"):
        if ch == "`":
            code = not code
        if ch == "|" and not code:
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    cells.append("".join(cur).strip())
    return cells


def walk(text: str):
    """Yield (kind, section, payload) for headings, table rows and fenced lines, fence-aware."""
    section, fence = "", False
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if FENCE.match(line):
            fence = not fence
            continue
        if fence:
            yield "code", section, line
            continue
        m = re.match(r"^(#{1,4})\s+(.*?)\s*#*$", line)
        if m:
            section = m.group(2)
            yield "heading", section, m.group(1) + " " + section
        elif line.lstrip().startswith("|"):
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if re.match(r"^\s*\|[\s:|-]+\|\s*$", line) or re.match(r"^\s*\|[\s:|-]+\|\s*$", nxt):
                continue
            yield "row", section, split_row(line)


def ticks(cell: str) -> list[str]:
    """Backticked spans of a table cell."""
    return re.findall(r"`([^`]+)`", cell)


def snapshot_docs(root: Path, version: str, source: str) -> dict:
    """Everything the diff compares, taken from one docs tree."""
    pages: dict[str, dict] = {}
    texts: dict[str, str] = {}
    for p in sorted(root.rglob("*.md")):
        pid = p.relative_to(root).with_suffix("").as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")
        meta, body = front(text)
        heads = [pay for kind, _, pay in walk(body) if kind == "heading"]
        pages[pid] = {"sha": sha(text), "title": next((h[2:] for h in heads if h.startswith("# ")), pid),
                      "headings": heads, "desc": meta.get("description", "")[:200]}
        texts[pid] = text
    snap = {"version": version, "source": source, "taken": date.today().isoformat(), "pages": pages,
            "commands": {}, "diagnostics": {}, "jac_toml": {}, "lint": {}, "env": {}, "plugins": {}, "skills": {}}
    for pid, text in texts.items():
        if pid.startswith("reference/diagnostics/"):
            for code in CODE.findall(text):
                snap["diagnostics"].setdefault(code, pid)
        if pid.startswith("skills/") and pid.endswith("/SKILL"):
            snap["skills"][pid.split("/")[1]] = pages[pid]["sha"]
    _commands(snap, texts.get("reference/commands", ""))
    _jac_toml(snap, texts.get("reference/jac-toml", ""))
    _lint(snap, texts.get("toolchain/lint", ""))
    _env(snap, texts.get("reference/environment", ""))
    _plugins(snap, texts.get("apps/plugins", ""))
    return snap


def _commands(snap: dict, text: str) -> None:
    """Commands with their options and usage forms, from the commands page."""
    cur = None
    for kind, _, pay in walk(text):
        if kind == "heading":
            m = re.match(r"^###\s+`neojac ([\w-]+)`", pay)
            if m:
                cur = snap["commands"].setdefault(m.group(1), {"options": [], "forms": []})
            elif pay.startswith("## "):
                cur = None
        elif cur is None:
            continue
        elif kind == "row":
            for span in ticks(pay[0]):
                tok = span.split()[0].rstrip(",") if span.split() else ""
                if tok.startswith("-") and tok not in cur["options"]:
                    cur["options"].append(tok)
        elif kind == "code" and pay.strip().startswith("neojac "):
            cur["forms"].append(" ".join(pay.split()))
    for c in snap["commands"].values():
        c["options"].sort()


def _jac_toml(snap: dict, text: str) -> None:
    """jac.toml keys with type, default and a digest of what they say."""
    for kind, sec, pay in walk(text):
        if kind == "row" and len(pay) >= 3 and re.fullmatch(r"`[\w.<>\"-]+`", pay[0]):
            desc = " | ".join(pay[3:])
            snap["jac_toml"][f"{sec}: {pay[0].strip('`')}"] = {
                "type": pay[1], "default": pay[2], "desc_sha": sha(desc), "desc": desc[:160]}


def _lint(snap: dict, text: str) -> None:
    """Lint rules with code, group and whether fmt applies them."""
    for kind, _, pay in walk(text):
        if kind == "row" and len(pay) >= 5 and re.fullmatch(r"[EW]\d+", pay[1]):
            snap["lint"][pay[0].strip("`")] = {"code": pay[1], "group": pay[3].strip("`"), "fix": pay[4][:80]}


def _env(snap: dict, text: str) -> None:
    """Environment variables with a digest of what they say."""
    for kind, _, pay in walk(text):
        if kind == "row" and len(pay) >= 3 and re.fullmatch(r"`[A-Z][A-Z0-9_<>]+`", pay[0]):
            snap["env"][pay[0].strip("`")] = {"sha": sha(" ".join(pay[1:])), "desc": " ".join(pay[2:])[:120]}


def _plugins(snap: dict, text: str) -> None:
    """Standard plugins and abstractions, one row each."""
    for kind, sec, pay in walk(text):
        low = sec.lower()
        if kind == "row" and ("standard plugins" in low or "abstractions" in low) \
                and re.fullmatch(r"`[a-z_][a-z0-9_]*`", pay[0]):
            snap["plugins"][f"{sec}: {pay[0].strip('`')}"] = {"sha": sha(" ".join(pay)), "row": " | ".join(pay)[:200]}


def run(cmd: list[str]) -> str:
    """Output of a command, or an empty string when it cannot run."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def installed_version(neojac: str) -> str:
    """The version `neojac --version` names."""
    m = re.search(r"neojac (\d+\.\d+\.\d+)", run([neojac, "--version"]))
    return m.group(1) if m else ""


def cmd_doctor(a: argparse.Namespace) -> int:
    """Print what neojac is installed and whether it would replace itself."""
    ver = installed_version(a.neojac)
    follows = Path.home() / ".neojac/update/follows"
    print(f"installed:        {ver or 'not found'}")
    print(f"NEOJAC_UPDATE:    {os.environ.get('NEOJAC_UPDATE', '(unset)')}")
    print(f"follows releases: {'YES (' + follows.read_text().strip() + ')' if follows.is_file() else 'no'}")
    print(f"snapshots:        {', '.join(sorted(p.stem for p in SNAP_DIR.glob('*.json'))) or 'none'}")
    if follows.is_file() and os.environ.get("NEOJAC_UPDATE", "").lower() not in ("off", "0", "false", "no"):
        print("WARNING: this neojac can replace itself; set NEOJAC_UPDATE=off or run `neojac update off`")
    return 0


def version_key(version: str) -> list[int]:
    """A version as numbers, so that 0.10.0 comes after 0.9.0."""
    return [int(n) for n in re.findall(r"\d+", version)]


def nearest_snapshot(version: str) -> dict | None:
    """The snapshot on disk of the nearest lower version, else of the nearest higher one; never the version's own."""
    mine = version_key(version)
    others = sorted((p for p in SNAP_DIR.glob("*.json") if version_key(p.stem) != mine), key=lambda p: version_key(p.stem))
    lower = [p for p in others if version_key(p.stem) < mine]
    found = lower[-1:] or others[:1]
    return json.loads(found[0].read_text()) if found else None


def area_warnings(old: dict | None, new: dict) -> list[str]:
    """A line for each area that came out empty, or at less than half of another snapshot's: a parser may have missed its page."""
    lines = []
    for area in AREAS:
        now, before = len(new[area]), len(old[area]) if old else 0
        if not now:
            lines.append(f"WARNING: {area} has 0 entries")
        elif now * 2 < before:
            lines.append(f"WARNING: {area} fell from {before} to {now}")
    return lines


def cmd_snapshot(a: argparse.Namespace) -> int:
    """Record the installed neojac's docs as bump/snapshots/<version>.json and cache the pages."""
    if a.docs:
        root, source = docs_root(Path(a.docs)), a.docs
    else:
        ver = installed_version(a.neojac)
        if ver != a.version:
            raise SystemExit(f"installed neojac is {ver or 'unknown'}, not {a.version}: snapshot what is installed")
        root, source = docs_root(Path(run([a.neojac, "docs", "--path"]))), "neojac docs --path"
    snap = snapshot_docs(root, a.version, source)
    nearest = nearest_snapshot(a.version)
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    out = SNAP_DIR / f"{a.version}.json"
    if out.is_file():
        old = json.loads(out.read_text())
        same = old["pages"] == snap["pages"]
        print(f"{out} exists; pages {'match' if same else 'DIFFER from'} the earlier snapshot (new one kept)")
    out.write_text(json.dumps(snap, indent=1, sort_keys=True) + "\n")
    cache = CACHE_DIR / a.version / "docs"
    if cache.exists():
        shutil.rmtree(cache)
    shutil.copytree(root, cache)
    print(f"{out}: {len(snap['pages'])} pages, {len(snap['commands'])} commands, "
          f"{len(snap['jac_toml'])} jac.toml keys, {len(snap['lint'])} lint rules, "
          f"{len(snap['diagnostics'])} diagnostic codes, {len(snap['skills'])} skills; text cached in {cache}")
    for line in area_warnings(nearest, snap):
        print(line)
    notes = [pid for pid in sorted(snap["pages"]) if RELEASE_NOTES.search(pid)]
    if notes:
        print(f"release notes in the docs: {', '.join(notes)}")
    return 0


def load(version: str) -> dict:
    """A snapshot by version."""
    p = SNAP_DIR / f"{version}.json"
    if not p.is_file():
        raise SystemExit(f"no snapshot for {version}: run `bump.py snapshot {version}` while it is installed")
    return json.loads(p.read_text())


def delta(old: dict, new: dict) -> dict:
    """Added, removed and changed keys of two dicts."""
    return {"added": sorted(set(new) - set(old)), "removed": sorted(set(old) - set(new)),
            "changed": sorted(k for k in set(old) & set(new) if old[k] != new[k])}


def diff_snaps(a: dict, b: dict) -> dict:
    """Compare two snapshots area by area."""
    out = {"from": a["version"], "to": b["version"]}
    pa, pb = a["pages"], b["pages"]
    d = delta({k: v["sha"] for k, v in pa.items()}, {k: v["sha"] for k, v in pb.items()})
    d["headings"] = {}
    for k in d["changed"]:
        ha, hb = pa[k]["headings"], pb[k]["headings"]
        d["headings"][k] = {"added": [h for h in hb if h not in ha], "removed": [h for h in ha if h not in hb]}
    base = {}
    for k in d["removed"]:
        base.setdefault(k.rsplit("/", 1)[-1], []).append(k)
    d["moved"] = {n: [x for x in d["added"] if x.rsplit("/", 1)[-1] == n]
                  for n in base if any(x.rsplit("/", 1)[-1] == n for x in d["added"])}
    out["pages"] = d
    for area in ("jac_toml", "lint", "env", "plugins", "skills"):
        out[area] = delta(a[area], b[area])
        out[area]["detail"] = {k: {"old": a[area][k], "new": b[area][k]} for k in out[area]["changed"]}
    ca, cb = a["commands"], b["commands"]
    out["commands"] = delta({k: 0 for k in ca}, {k: 0 for k in cb})
    out["commands"]["detail"] = {}
    for k in sorted(set(ca) & set(cb)):
        o = {"options_added": sorted(set(cb[k]["options"]) - set(ca[k]["options"])),
             "options_removed": sorted(set(ca[k]["options"]) - set(cb[k]["options"])),
             "forms_added": [f for f in cb[k]["forms"] if f not in ca[k]["forms"]],
             "forms_removed": [f for f in ca[k]["forms"] if f not in cb[k]["forms"]]}
        if any(o.values()):
            out["commands"]["detail"][k] = o
    da, db = a["diagnostics"], b["diagnostics"]
    out["diagnostics"] = delta(da, db)
    out["diagnostics"]["where"] = {c: db[c] for c in out["diagnostics"]["added"]}
    return out


def bullets(items, limit=400) -> str:
    """Markdown bullets, capped."""
    items = list(items)
    lines = [f"- {i}" for i in items[:limit]]
    if len(items) > limit:
        lines.append(f"- ... {len(items) - limit} more")
    return "\n".join(lines) or "- none"


def write_reports(d: dict, out: Path) -> None:
    """Write one markdown file per area."""
    out.mkdir(parents=True, exist_ok=True)
    p = d["pages"]
    rows = sorted(p["headings"].items(), key=lambda kv: -(len(kv[1]["added"]) + len(kv[1]["removed"])))
    (out / "pages.md").write_text(
        f"# Pages {d['from']} to {d['to']}\n\n## Added ({len(p['added'])})\n{bullets(p['added'])}\n\n"
        f"## Removed ({len(p['removed'])})\n{bullets(p['removed'])}\n\n"
        f"## Moved (same file name, other directory)\n{bullets(f'{n}: {v}' for n, v in p['moved'].items())}\n\n"
        f"## Changed ({len(p['changed'])}), most heading changes first\n" + bullets(
            f"{k}: +{len(v['added'])} -{len(v['removed'])} headings"
            + (f" (+ {'; '.join(h.lstrip('# ') for h in v['added'][:4])})" if v["added"] else "")
            + (f" (- {'; '.join(h.lstrip('# ') for h in v['removed'][:4])})" if v["removed"] else "")
            for k, v in rows) + "\n")
    c = d["commands"]
    (out / "commands.md").write_text(
        f"# Commands\n\n## New commands\n{bullets(c['added'])}\n\n## Removed commands\n{bullets(c['removed'])}\n\n"
        "## Changed commands\n" + bullets(
            f"`neojac {k}`: " + "; ".join(f"{n.replace('_', ' ')}: {', '.join(map(str, v))}" for n, v in o.items() if v)
            for k, o in c["detail"].items()) + "\n")
    (out / "diagnostics.md").write_text(
        f"# Diagnostic codes\n\n## New ({len(d['diagnostics']['added'])})\n"
        + bullets(f"{k} (in {v})" for k, v in d["diagnostics"]["where"].items())
        + f"\n\n## No longer mentioned ({len(d['diagnostics']['removed'])})\n{bullets(d['diagnostics']['removed'])}\n")
    for area, title in (("jac_toml", "jac.toml keys"), ("lint", "Lint rules"), ("env", "Environment variables"),
                        ("plugins", "Plugins and abstractions"), ("skills", "Skills")):
        a = d[area]
        changed = []
        for k, v in a["detail"].items():
            if not isinstance(v["old"], dict):
                changed.append(k)
                continue
            keys = sorted(x for x in set(v["old"]) | set(v["new"]) if v["old"].get(x) != v["new"].get(x))
            shown = "; ".join(f"{x}: `{str(v['old'].get(x, ''))[:60]}` -> `{str(v['new'].get(x, ''))[:60]}`"
                              for x in keys if x not in ("desc", "sha", "row"))
            changed.append(f"{k}: {shown or 'text changed'}")
        (out / f"{area.replace('_', '-')}.md").write_text(
            f"# {title}\n\n## Added ({len(a['added'])})\n{bullets(a['added'])}\n\n## Removed ({len(a['removed'])})\n"
            f"{bullets(a['removed'])}\n\n## Changed ({len(a['changed'])})\n{bullets(changed)}\n")
    counts = {k: (len(d[k]["added"]), len(d[k]["removed"]), len(d[k]["changed"]) if "changed" in d[k] else 0)
              for k in ("pages", "commands", "diagnostics", "jac_toml", "lint", "env", "plugins", "skills")}
    (out / "summary.md").write_text(
        f"# neojac {d['from']} to {d['to']}\n\n| Area | Added | Removed | Changed |\n|---|---|---|---|\n"
        + "\n".join(f"| {k} | {a} | {r} | {c} |" for k, (a, r, c) in counts.items())
        + "\n\nRead the area files here with grep, not whole. Then run `bump.py impact`.\n")
    (out / "diff.json").write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")


def cmd_diff(a: argparse.Namespace) -> int:
    """Compare two snapshots and write bump/<from>-<to>/."""
    d = diff_snaps(load(a.old), load(a.new))
    out = Path("bump") / f"{a.old}-{a.new}"
    write_reports(d, out)
    print((out / "summary.md").read_text())
    return 0


def project_files(root: Path):
    """Project files worth scanning, skipping generated directories."""
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            p = Path(dirpath) / f
            if p.suffix in SCAN_EXT:
                yield p


def cmd_impact(a: argparse.Namespace) -> int:
    """List the project's files that the removed and changed things touch."""
    root = Path(a.root)
    d = json.loads((Path("bump") / f"{a.old}-{a.new}" / "diff.json").read_text())
    files = {p: p.read_text(encoding="utf-8", errors="replace") for p in project_files(root)}
    gaps = {p: t for p, t in files.items() if p.parent.name == "gaps" and not p.name.startswith("_")}

    def hits(term: str, only=None) -> list[str]:
        pat = re.compile(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])")
        return [str(p.relative_to(root)) for p, t in files.items()
                if (only is None or only(p)) and pat.search(t)][:6]

    sections: list[tuple[str, list[str]]] = []

    def add(title: str, terms, only=None, label=lambda t: t):
        lines = []
        for t in terms:
            h = hits(t if isinstance(t, str) else t[0], only)
            if h:
                lines.append(f"- {label(t)}: {', '.join(h)}")
        sections.append((title, lines))

    toml = lambda p: p.name == "jac.toml" or p.suffix == ".jac" or p.name == "CLAUDE.md" or ".claude" in p.parts
    key = lambda k: k.split(": ", 1)[-1].split(".")[-1]
    add("jac.toml keys removed, still used", [k for k in d["jac_toml"]["removed"]], toml, label=lambda k: k)
    used_changed = []
    for k in d["jac_toml"]["changed"]:
        name = key(k)
        tomls = [str(p.relative_to(root)) for p, t in files.items()
                 if p.name == "jac.toml" and re.search(rf"^\s*{re.escape(name)}\s*=", t, re.M)]
        if tomls:
            ch = d["jac_toml"]["detail"][k]
            what = ", ".join(x for x in ("type", "default", "desc_sha") if ch["old"].get(x) != ch["new"].get(x))
            used_changed.append(f"- {k}: {what.replace('desc_sha', 'meaning')} changed; used in {', '.join(tomls[:5])}")
    sections.append(("jac.toml keys we use whose meaning changed (read their docs)", used_changed))
    add("Lint rules removed", d["lint"]["removed"])
    sections.append(("Lint rules changed", [
        f"- {k}: " + "; ".join(f"{x}: `{o}` -> `{d['lint']['detail'][k]['new'][x]}`"
                               for x, o in d["lint"]["detail"][k]["old"].items()
                               if o != d["lint"]["detail"][k]["new"][x]) for k in d["lint"]["changed"]]))
    add("Environment variables removed", d["env"]["removed"])
    add("Commands removed", d["commands"]["removed"], label=lambda c: f"neojac {c}")
    flags = [f"{c} {f}" for c, o in d["commands"]["detail"].items() for f in o["options_removed"]]
    add("Options removed", flags, label=lambda t: t)
    add("Diagnostic codes no longer mentioned", d["diagnostics"]["removed"],
        only=lambda p: p.parent.name == "gaps" or p.name in ("CLAUDE.md", "PLAN.md"))
    add("Plugins or abstractions removed", [k.split(": ")[-1] for k in d["plugins"]["removed"]])
    add("Pages removed", d["pages"]["removed"])
    changed_pages = set(d["pages"]["changed"]) | set(d["pages"]["added"])
    cited: list[str] = []
    for p, t in sorted(gaps.items()):
        pages = sorted({m.group(1) for m in re.finditer(r"(?<![\w/])((?:accel|apps|interop|language|library|reference|"
                                                           r"skills|start|toolchain)/[\w./-]+?)(?:\.md)?(?=[\s`)\],;:]|$)", t)
                        if m.group(1) in changed_pages or m.group(1).rstrip("/") in changed_pages})
        if pages:
            cited.append(f"- {p.stem}: {', '.join(pages)}")
    sections.append(("Gaps citing pages that changed (re-test these first)", cited))
    out = Path("bump") / f"{a.old}-{a.new}" / "impact.md"
    out.write_text(f"# Impact on this project, {a.old} to {a.new}\n\n" + "\n\n".join(
        f"## {t} ({len(ls)})\n" + ("\n".join(ls) if ls else "- none") for t, ls in sections) + "\n")
    print(out.read_text())
    _page_diffs(d, a, cited)
    return 0


def _page_diffs(d: dict, a: argparse.Namespace, cited: list[str]) -> None:
    """Write a text diff for every cited page that changed, when both versions' text is cached."""
    ca, cb = CACHE_DIR / a.old / "docs", CACHE_DIR / a.new / "docs"
    if not (ca.is_dir() and cb.is_dir()):
        print(f"(no cached page text for {a.old} and {a.new}: text diffs skipped)")
        return
    pages = sorted({pg.strip() for ln in cited for pg in ln.split(": ", 1)[1].split(",")})
    out = Path("bump") / f"{a.old}-{a.new}" / "page-diffs"
    out.mkdir(parents=True, exist_ok=True)
    for pid in pages:
        fa, fb = ca / f"{pid}.md", cb / f"{pid}.md"
        old = fa.read_text(errors="replace").splitlines() if fa.is_file() else []
        new = fb.read_text(errors="replace").splitlines() if fb.is_file() else []
        text = "\n".join(list(difflib.unified_diff(old, new, f"{a.old}/{pid}", f"{a.new}/{pid}", lineterm="", n=1))[:500])
        (out / (pid.replace("/", "__") + ".diff")).write_text(text + "\n")
    print(f"page text diffs: {len(pages)} in {out}")


def cmd_list(a: argparse.Namespace) -> int:
    """List snapshots."""
    for p in sorted(SNAP_DIR.glob("*.json")):
        s = json.loads(p.read_text())
        print(f"{s['version']}  taken {s['taken']}  {len(s['pages'])} pages  source: {s['source']}")
    return 0


def fixture_docs(root: Path, new: bool) -> None:
    """A made-up docs tree with something for every area; `new` changes it in ways the tool must report."""
    options = "| `--to` | Where |\n" + ("" if new else "| `--plain` | Plain |\n")
    commands = "".join(f"### `neojac {name}`\n\n```sh\nneojac {name} .\n```\n\n"
                       for name in (["draw"] if new else ["draw", "sketch", "trace", "weigh"]))
    commands = commands.replace("### `neojac draw`\n\n", f"### `neojac draw`\n\n| Option | Does |\n|---|---|\n{options}\n")
    env = "" if new else "| `FIXTURE_COLOUR` | colour | whether to colour |\n"
    pages = {
        "start/install": "# Install\n",
        "reference/commands": f"# Commands\n\n## Every command\n\n{commands}",
        "reference/jac-toml": "# jac.toml\n\n## [check.lint]\n\n| Key | Type | Default | Meaning |\n|---|---|---|---|\n"
                              f"| `ignore` | list | [] | {'only by hand' if new else 'rules left out'} |\n",
        "toolchain/lint": "# Lint\n\n| Rule | Code | Level | Group | Fix |\n|---|---|---|---|---|\n"
                          "| `unused` | W1001 | warn | `tidy` | removes it |\n",
        "reference/environment": f"# Environment\n\n| Name | Value | Meaning |\n|---|---|---|\n{env}",
        "apps/plugins": "# Plugins\n\n## The standard plugins\n\n| Plugin | For |\n|---|---|\n| `sqlite` | store |\n",
        "reference/diagnostics/e1": "# E1\n\nE1001 and E1002.\n",
        "skills/writing/SKILL": "# Writing\n",
    }
    if new:
        pages["start/whats-new"] = "# What is new\n"
    for pid, text in pages.items():
        (root / f"{pid}.md").parent.mkdir(parents=True, exist_ok=True)
        (root / f"{pid}.md").write_text(text, encoding="utf-8")


def cmd_selftest(_: argparse.Namespace) -> int:
    """Run the tool on two made-up docs trees in a temporary directory and say what did not come out as it should."""
    failed: list[str] = []
    count = 0

    def expect(what: str, holds: bool) -> None:
        nonlocal count
        count += 1
        if not holds:
            failed.append(what)

    def said(*argv: str) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(list(argv))
        return out.getvalue()

    back = os.getcwd()
    with tempfile.TemporaryDirectory() as work:
        try:
            os.chdir(work)
            fixture_docs(Path("old"), new=False)
            fixture_docs(Path("new"), new=True)
            Path("jac.toml").write_text('[check.lint]\nignore = ["unused"]\n')
            Path("skill.md").write_text("Run `neojac draw --plain`.\n")
            first = said("snapshot", "0.0.1", "--docs", "old")
            expect("a first snapshot with every area filled warns of nothing", "WARNING" not in first)
            expect("a docs tree without release notes names none", "release notes" not in first)
            snap = load("0.0.1")
            expect("every area is read", [len(snap[a]) for a in AREAS] == [4, 1, 1, 1, 1, 1, 2, 8])
            second = said("snapshot", "0.0.2", "--docs", "new")
            expect("an empty area is warned of", "WARNING: env has 0 entries" in second)
            expect("a fall of more than half is warned of", "WARNING: commands fell from 4 to 1" in second)
            expect("only those two areas are warned of", second.count("WARNING") == 2)
            expect("release notes are named", "release notes in the docs: start/whats-new" in second)
            half = {a: dict.fromkeys(range(2)) for a in AREAS}
            expect("a fall to exactly half is not warned of", area_warnings({a: dict.fromkeys(range(4)) for a in AREAS}, half) == [])
            said("diff", "0.0.1", "0.0.2")
            changes = json.loads(Path("bump/0.0.1-0.0.2/diff.json").read_text())
            expect("a removed option is found", changes["commands"]["detail"]["draw"]["options_removed"] == ["--plain"])
            expect("removed commands are found", changes["commands"]["removed"] == ["sketch", "trace", "weigh"])
            expect("a changed key is found", changes["jac_toml"]["changed"] == ["[check.lint]: ignore"])
            report = said("impact", "0.0.1", "0.0.2")
            expect("impact names the file that uses a removed option", "- draw --plain: skill.md" in report)
            expect("impact names the changed key we use", "[check.lint]: ignore: meaning changed; used in jac.toml" in report)
            expect("the snapshots are listed", said("list").count("source: ") == 2)
            Path("elsewhere").mkdir()
            os.chdir("elsewhere")  # a second set of snapshots, to see which one a new snapshot is compared with

            def falls(version: str, docs: str) -> bool:
                return "WARNING: commands fell from 4 to 1" in said("snapshot", version, "--docs", f"../{docs}")

            def start(*versions: tuple[str, str]) -> None:
                for path in SNAP_DIR.glob("*.json"):
                    path.unlink()
                for version, docs in versions:
                    said("snapshot", version, "--docs", f"../{docs}")

            start(("0.0.1", "new"), ("0.0.9", "old"))
            expect("the nearest lower version is compared, not a higher one", not falls("0.0.5", "new"))
            start(("0.0.1", "old"), ("0.0.4", "new"))
            expect("of two lower versions the nearer one is compared", not falls("0.0.5", "new"))
            start(("0.0.9", "old"), ("0.0.10", "new"))
            expect("with only higher versions, the nearest of them is compared", falls("0.0.5", "new"))
            start(("0.0.9", "new"), ("0.0.10", "old"))
            expect("a farther higher version is not compared", not falls("0.0.5", "new"))
            expect("versions are ordered as numbers: 0.0.10 is the lower neighbour of 0.0.11", falls("0.0.11", "new"))
            start(("0.0.5", "new"), ("0.0.9", "old"))
            expect("a version is not compared with its own earlier snapshot", falls("0.0.5", "new"))
        finally:
            os.chdir(back)
    for what in failed:
        print(f"FAILED: {what}")
    print(f"selftest: {count - len(failed)} of {count} checks passed")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    """Parse the command line and run a subcommand."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--neojac", default="neojac")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    sub.add_parser("selftest").set_defaults(fn=cmd_selftest)
    s = sub.add_parser("snapshot")
    s.add_argument("version")
    s.add_argument("--docs")
    s.set_defaults(fn=cmd_snapshot)
    for name, fn in (("diff", cmd_diff), ("impact", cmd_impact)):
        q = sub.add_parser(name)
        q.add_argument("old")
        q.add_argument("new")
        q.add_argument("--root", default=".")
        q.set_defaults(fn=fn)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
