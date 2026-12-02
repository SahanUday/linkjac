"""Tests of gaps.py on small fixture trees. `python3 tools/test_gaps.py`; the site tests need the `markdown` package."""
import argparse
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gaps  # noqa: E402

# Written in two parts so that this file holds no marker of its own.
MARK = "WORKAROUND" "(GAP-001)"
HAS_MARKDOWN = importlib.util.find_spec("markdown") is not None


def gap_text(gap_id: str, status: str = "open", kind: str = "bug", extra: str = "") -> str:
    return (
        f"---\nid: {gap_id}\ntitle: Title of {gap_id}\nkind: {kind}\nseverity: minor\nstatus: {status}\narea: other\n"
        f"milestone: M0\nfound: 2026-01-01\nneojac: 0.1.0\n{extra}---\n\n## Symptom\nIt broke.\n\n"
        "## Repro\n```sh\nneojac --version\n```\n\n## Expected\nNo break.\n\n## Workaround\nNone.\n\n## Cause\nUnknown.\n"
    )


class Tree(unittest.TestCase):
    """gaps.py pointed at a fixture tree for the length of one test."""

    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        before = (gaps.ROOT, gaps.GAPS, gaps.JOURNAL, gaps.PLAN)
        self.addCleanup(lambda: [setattr(gaps, n, v) for n, v in zip(("ROOT", "GAPS", "JOURNAL", "PLAN"), before)])
        gaps.ROOT, gaps.GAPS = self.root, self.root / "gaps"
        gaps.JOURNAL, gaps.PLAN = self.root / "journal", self.root / "PLAN.md"
        self.write("gaps/_TEMPLATE.md", "")

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def gap(self, gap_id: str, **given) -> Path:
        return self.write(f"gaps/{gap_id}-x.md", gap_text(gap_id, **given))

    def recheck(self, gap_id: str, version: str, outcome: str, note: str = "seen", pending: bool = False) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            gaps.cmd_recheck(argparse.Namespace(gap=gap_id, version=version, outcome=outcome, note=note, pending=pending))

    def errors(self) -> str:
        return "\n".join(gaps.check_all()[0])


class CommentLayout(Tree):
    def test_markers_and_descriptions_come_from_the_source(self):
        self.gap("GAP-001", status="worked-around")
        self.write("app/tags.jac", f'"""Tags: what they are."""\n\n# {MARK}: why.\ndef f {{ }}\n')
        self.write("plugins/p/p.jac", f'"""P."""\n# {MARK}: here too.\n')
        self.assertEqual(self.errors(), "")
        self.assertEqual(gaps.scan_code()[0], {"GAP-001": ["app/tags.jac:3", "plugins/p/p.jac:2"]})
        self.assertEqual(gaps.module_docs(), [("tags.jac", "Tags: what they are.")])


class NotesLayout(Tree):
    NOTES = ("# tags\n\nTags: what the notes\nsay they are.\n\nA second paragraph.\n\n## f\n\nWhat f is for.\n\n"
             f"{MARK}: why,\nover two lines of workaround text.\n")

    def test_markers_and_descriptions_come_from_the_notes(self):
        self.gap("GAP-001", status="worked-around")
        self.write("app/tags.jac", "def f { }\n")
        self.write("app/notes/tags.md", self.NOTES)
        self.assertEqual(self.errors(), "")
        refs, warnings = gaps.scan_code()
        self.assertEqual(refs, {"GAP-001": ["app/notes/tags.md:12"]})
        self.assertEqual(warnings, [])
        self.assertEqual(gaps.module_docs(), [("tags.jac", "Tags: what the notes say they are.")])

    def test_notes_beside_a_module_in_a_folder_and_at_the_root(self):
        self.gap("GAP-001", status="worked-around")
        self.write("app/ui/list.jac", "def f { }\n")
        self.write("app/ui/notes/list.md", "# list\n\nBeside the module.\n")
        self.write("app/ui/form.jac", '"""From the docstring."""\n')
        self.write("app/cli.jac", "def f { }\n")
        self.write("notes/cli.md", f"# cli\n\nAt the root.\n\n## f\n{MARK}: why.\n")
        self.assertEqual(self.errors(), "")
        self.assertEqual(gaps.scan_code()[0], {"GAP-001": ["notes/cli.md:6"]})
        self.assertEqual(dict(gaps.module_docs()),
                         {"cli.jac": "At the root.", "ui/form.jac": "From the docstring.", "ui/list.jac": "Beside the module."})

    def test_markers_joined_into_one_paragraph_are_each_counted(self):
        for gap_id in ("GAP-001", "GAP-002", "GAP-003"):
            self.gap(gap_id, status="worked-around")
        other = MARK.replace("001", "002")
        last = MARK.replace("001", "003")
        self.write("app/notes/a.md", f"# a\n\nA.\n\n## f\n\nWhat f is for.\n{MARK}: one.\n{other}: two.\nSee {last} too.\n")
        self.assertEqual(self.errors(), "")
        self.assertEqual(gaps.scan_code()[0], {"GAP-001": ["app/notes/a.md:8"], "GAP-002": ["app/notes/a.md:9"],
                                               "GAP-003": ["app/notes/a.md:10"]})
        self.assertEqual([w for w in gaps.check_all()[1] if "a.md" in w], [])

    def test_a_marker_that_starts_its_own_paragraph_is_counted_once(self):
        self.gap("GAP-001", status="worked-around")
        self.write("app/notes/a.md", f"# a\n\nA.\n\n## f\n\n{MARK}: why,\nover two lines.\n\nMore.\n\n### g\n\n{MARK}: there.\n")
        self.assertEqual(self.errors(), "")
        self.assertEqual(gaps.scan_code()[0], {"GAP-001": ["app/notes/a.md:7", "app/notes/a.md:14"]})

    def test_a_marker_above_any_declaration_heading_is_not_counted_and_is_said(self):
        self.gap("GAP-001", status="worked-around")
        self.write("app/notes/tags.md", f"{MARK}: before the title.\n\n# tags\n\nSee {MARK}.\n\n## f\n\nWhat f is for.\n")
        self.assertIn(f"no {MARK}", self.errors())
        self.assertEqual(gaps.scan_code()[0], {})
        self.assertEqual(sum("marker not counted" in w for w in gaps.check_all()[1]), 2)


class SmellEscape(Tree):
    def test_a_line_named_in_the_smell_file_is_no_smell_and_nothing_else_is_let_off(self):
        self.write("app/a.py", "x = 1  # for now\ny = 2  # temporarily\n")
        self.write("app/b.py", "z = 3  # for now\n")
        self.assertEqual(sum("without a GAP marker" in w for w in gaps.check_all()[1]), 3)
        self.write("gaps/_smell-ok.txt", "# why: the original's help text\napp/a.py | # for now\n")
        warned = [w for w in gaps.check_all()[1] if "without a GAP marker" in w]
        self.assertEqual(len(warned), 2)
        self.assertFalse(any("a.py:1:" in w for w in warned))
        self.assertTrue(any("a.py:2:" in w for w in warned) and any("b.py:1:" in w for w in warned))


class Versions(Tree):
    def test_resolved_needs_fixed_in_and_no_marker(self):
        self.gap("GAP-001", status="resolved")
        self.assertIn("needs `fixed-in`", self.errors())
        self.gap("GAP-001", status="resolved", extra="fixed-in: 0.2.0\n")
        self.assertEqual(self.errors(), "")
        self.write("app/notes/a.md", f"## f\n\n{MARK}: still here.\n")
        self.assertIn(f"resolved, but {MARK}", self.errors())

    def test_versions_must_look_like_one_and_a_regression_needs_its_own(self):
        self.gap("GAP-001", kind="regression")
        self.assertIn("needs `introduced-in`", self.errors())
        self.gap("GAP-001", kind="regression", extra="introduced-in: soon\nfixed-in: 0.2\n")
        self.assertIn("`introduced-in` must be a version", self.errors())
        self.assertIn("`fixed-in` must be a version", self.errors())
        self.gap("GAP-001", kind="regression", extra="introduced-in: 0.2.0\n")
        self.assertEqual(self.errors(), "")

    def test_recheck_resolved_sets_status_and_fixed_in(self):
        path = self.gap("GAP-001")
        self.recheck("GAP-001", "0.2.0", "resolved", "runs\n now")
        found = gaps.Gap(path)
        self.assertEqual((found.get("status"), found.get("fixed-in")), ("resolved", "0.2.0"))
        self.assertEqual([r[1:] for r in gaps.rechecks(found)], [("0.2.0", "resolved", "runs now")])
        self.assertEqual(self.errors(), "")

    def test_other_outcomes_only_add_a_line(self):
        path = self.gap("GAP-001")
        for version, outcome in (("0.2.0", "still-open"), ("0.3.0", "changed"), ("0.4.0", "needs-human")):
            before = path.read_text()
            self.recheck("GAP-001", version, outcome)
            self.assertTrue(path.read_text().startswith(before.rstrip()))
        self.assertEqual([r[2] for r in gaps.rechecks(gaps.Gap(path))], ["still-open", "changed", "needs-human"])
        self.assertEqual(path.read_text().count("## Rechecks"), 1)
        self.assertEqual(gaps.Gap(path).get("status"), "open")

    def test_a_line_joins_its_section_when_another_follows(self):
        path = self.write("gaps/GAP-001-x.md", gap_text("GAP-001") + "\n## Rechecks\n- 2026-01-02 neojac 0.2.0: changed. a\n\n## Extra\ntext\n")
        self.recheck("GAP-001", "0.3.0", "still-open", "b")
        self.assertEqual([r[3] for r in gaps.rechecks(gaps.Gap(path))], ["a", "b"])
        self.assertIn("\n\n## Extra\ntext\n", path.read_text())

    def test_unknown_outcomes_gaps_and_versions_are_refused(self):
        path = self.gap("GAP-001")
        before = path.read_text()
        for gap_id, version, note in (("GAP-002", "0.2.0", "x"), ("GAP-001", "new", "x"), ("GAP-001", "0.2.0", " ")):
            with self.assertRaises(SystemExit):
                self.recheck(gap_id, version, "resolved", note)
        argv = sys.argv
        self.addCleanup(setattr, sys, "argv", argv)
        sys.argv = ["gaps.py", "recheck", "GAP-001", "0.2.0", "fixed", "--note", "x"]
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            gaps.main()
        self.assertEqual(path.read_text(), before)


class HumanMode(Tree):
    def track(self) -> None:
        for args in (["init", "-q"], ["add", "-A"]):
            subprocess.run(["git", "-C", str(self.root), *args], check=True)

    def check(self, actions: str = "") -> tuple[int, str]:
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": actions}), contextlib.redirect_stdout(out):
            code = gaps.cmd_check(argparse.Namespace(hook_edit=False, hook_stop=False, quiet=True))
        return code, out.getvalue()

    def test_a_tracked_jac_toml_that_names_it_is_warned_of_and_is_no_error(self):
        self.write("app/jac.toml", "[check.lint]\nhuman_mode = true\n")
        self.write("plugins/p/jac.toml", "check = { lint = { human_mode = false } }\n")
        for number in range(8):
            self.write(f"app/m{number}.py", "# a hack\n")
        self.track()
        code, said = self.check()
        self.assertEqual(code, 0)
        self.assertIn(f"warn:  app/jac.toml:2: {gaps.HUMAN_MODE_SAID}", said)
        self.assertIn(f"warn:  plugins/p/jac.toml:1: {gaps.HUMAN_MODE_SAID}", said)
        self.assertNotIn("::warning", said)

    def test_ci_gets_an_annotation(self):
        self.write("app/jac.toml", "[check.lint]\nhuman_mode = true\n")
        self.track()
        self.assertIn(f"::warning file=app/jac.toml,line=2::{gaps.HUMAN_MODE_SAID}", self.check("true")[1])

    def test_comments_other_files_and_untracked_ones_are_not_warned_of(self):
        self.write("app/jac.toml", "# never human_mode\nignore = [] # human_mode\n")
        self.write("app/old-jac.toml", "human_mode = true\n")
        self.write("app/notes/a.md", "human_mode = true in jac.toml\n")
        self.track()
        self.write("libraries/l/jac.toml", "human_mode = true\n")
        self.assertNotIn("human_mode", self.check("true")[1])


class Update(Tree):
    def update(self) -> list[str]:
        self.write("PLAN.md", "| ID | Milestone | Status | Done when |\n|---|---|---|---|\n| M0 | Setup | todo | shown |\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            gaps.cmd_update(argparse.Namespace())
        return [line for line in out.getvalue().splitlines() if "Parity" in line]

    def test_each_target_is_reported_from_its_own_file(self):
        self.write("parity/results.json", '{"passed": 7, "total": 7}')
        self.write("parity/results-port.json", '{"passed": 5, "total": 7}')
        self.assertEqual(self.update(), ["**Parity, original:** 7/7 checks pass (`parity/results.json`).",
                                         "**Parity, port:** 5/7 checks pass (`parity/results-port.json`)."])

    def test_the_port_is_never_said_to_match_the_original(self):
        self.write("parity/results.json", '{"passed": 7, "total": 7}')
        self.write("parity/results-port.json", '{"passed": 7, "total": 7}')
        self.assertNotIn("match", "\n".join(self.update()))

    def test_a_missing_or_broken_file_is_said_and_hides_nothing_else(self):
        self.write("parity/results-port.json", '{"passed": 5, "total": 7}')
        self.assertEqual(self.update(), ["**Parity, original:** no results file (`parity/results.json`).",
                                         "**Parity, port:** 5/7 checks pass (`parity/results-port.json`)."])
        for broken in ("{", "{}", "[]"):
            self.write("parity/results.json", broken)
            self.assertIn("**Parity, original:** results file not readable", self.update()[0])


@unittest.skipUnless(HAS_MARKDOWN, "needs the markdown package")
class Site(Tree):
    def build(self) -> dict[str, str]:
        out = self.root / "site"
        gaps.build_site(out)
        return {p.relative_to(out).as_posix(): p.read_text(encoding="utf-8") for p in out.rglob("*.html")}

    def test_the_plan_page_shows_the_queue_and_stops_at_the_next_section(self):
        self.write("PLAN.md", "| ID | Milestone | Status | Done when |\n|---|---|---|---|\n| M0 | Setup | todo | shown |\n\n"
                   "### Queued after the bump\n\n- [ ] Q1 first thing\n\n#### Detail\n\nmore words\n\n"
                   "## Security review\n\nnot for the plan page\n")
        plan = self.build()["plan.html"]
        self.assertIn("Queued after the bump", plan)
        self.assertIn("Q1 first thing", plan)
        self.assertIn("more words", plan)
        self.assertNotIn("not for the plan page", plan)

    def test_resolved_upgrades_and_versions(self):
        self.gap("GAP-001")
        self.gap("GAP-002", kind="regression", extra="introduced-in: 0.2.0\n")
        self.gap("GAP-003")
        self.gap("GAP-004")
        self.recheck("GAP-001", "0.2.0", "resolved", "fixed <now>")
        self.recheck("GAP-003", "0.2.0", "changed", "differs")
        self.recheck("GAP-004", "0.2.0", "changed", "differs")
        self.recheck("GAP-004", "0.2.0", "still-open", "was a slip")
        for name in ("summary.md", "result.md", "adopt.md"):
            self.write(f"bump/0.1.0-0.2.0/{name}", f"# words of {name}\n")
        self.write("bump/0.2.0-0.10.0/summary.md", "# not finished\n")
        pages = self.build()
        self.assertEqual(self.errors(), "")
        resolved = pages["resolved.html"]
        self.assertIn("Fixed in 0.2.0", resolved)
        self.assertIn("fixed &lt;now&gt;", resolved)
        self.assertNotIn("GAP-003", resolved)
        upgrades = pages["upgrades.html"]
        self.assertIn("neojac 0.1.0 to 0.2.0", upgrades)
        self.assertNotIn("0.10.0", upgrades)
        self.assertIn("words of adopt.md", upgrades)
        parts = upgrades.split("<h3>")
        self.assertEqual([("GAP-001" in p, "GAP-002" in p, "GAP-003" in p, "GAP-004" in p) for p in parts[1:]],
                         [(True, False, False, False), (False, True, False, False), (False, False, False, False),
                          (False, False, True, False)])
        index = pages["index.html"]
        self.assertIn("<h2>Versions</h2>", index)
        self.assertIn("<tr><td>0.2.0</td><td>0</td><td>1</td><td>1</td></tr>", index)
        self.assertIn("<tr><td>0.1.0</td><td>4</td><td>0</td><td>0</td></tr>", index)
        self.assertIn('href="resolved.html"', index)
        self.assertIn('href="upgrades.html"', index)
        self.assertIn('id="resolved"', pages["gaps.html"])
        gap_page = pages["gaps/GAP-001.html"]
        self.assertIn('<ol class="timeline">', gap_page)
        self.assertEqual(gap_page.count("<h2>Rechecks</h2>"), 1)

    def test_a_gap_resolved_with_its_workaround_still_in_the_code(self):
        self.gap("GAP-001", status="worked-around")
        self.write("app/notes/a.md", f"# a\n\n## f\n\n{MARK}: still here.\n")
        self.recheck("GAP-001", "0.2.0", "resolved", "the symptom is gone", pending=True)
        text = gaps.load_gaps()[0]
        self.assertEqual((text.get("status"), text.get("fixed-in")), ("worked-around", ""))
        self.assertEqual(gaps.pending_removal(text), "0.2.0")
        self.assertEqual(self.errors(), "")
        pages = self.build()
        self.assertIn("Resolved, with the workaround still in the code", pages["resolved.html"])
        self.assertIn("[pending removal] the symptom is gone", pages["resolved.html"])
        self.assertNotIn("Fixed in 0.2.0", pages["resolved.html"])
        self.write("app/notes/a.md", "# a\n\n## f\n\nWhat f is for.\n")
        self.recheck("GAP-001", "0.2.0", "resolved", "removed")
        again = gaps.load_gaps()[0]
        self.assertEqual((again.get("status"), again.get("fixed-in"), gaps.pending_removal(again)), ("resolved", "0.2.0", ""))
        self.assertEqual(self.errors(), "")

    def test_pending_needs_a_marker_and_the_outcome_resolved(self):
        self.gap("GAP-001")
        for outcome in ("resolved", "changed"):
            with self.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()):
                self.recheck("GAP-001", "0.2.0", outcome, "seen", pending=True)

    def test_empty_pages_say_so(self):
        self.gap("GAP-001")
        pages = self.build()
        self.assertIn("No gap is resolved yet", pages["resolved.html"])
        self.assertIn("No version change has a result yet", pages["upgrades.html"])


if __name__ == "__main__":
    unittest.main()
