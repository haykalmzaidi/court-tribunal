"""Smoke tests for the COURT skill. Standard library only.

Run from the repository root:

    python -m unittest discover -s tests -v
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / ".opencode" / "skills" / "court"
COURT_PY = SKILL_DIR / "court.py"
JURORS = SKILL_DIR / "jurors.json"
DOCKET = ROOT / ".court" / "docket_gen.py"


def run(args, cwd=ROOT, timeout=120):
    return subprocess.run(
        [sys.executable, *map(str, args)],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


class TestSkillLayout(unittest.TestCase):
    def test_required_files(self):
        for name in ("SKILL.md", "court.py", "jurors.json"):
            self.assertTrue((SKILL_DIR / name).is_file(), "missing " + name)

    def test_skill_frontmatter(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---"))
        frontmatter = text.split("---", 2)[1]
        self.assertIn("name: court", frontmatter)
        self.assertIn("license: MIT", frontmatter)

    def test_jurors_schema(self):
        data = json.loads(JURORS.read_text(encoding="utf-8"))
        archetypes = data["epistemic_archetypes"]
        self.assertGreaterEqual(len(archetypes), 12)
        ids = [a["id"] for a in archetypes]
        self.assertEqual(len(ids), len(set(ids)), "duplicate archetype ids")
        for archetype in archetypes:
            for key in ("id", "name", "method", "lens"):
                self.assertTrue(archetype.get(key), f"{archetype.get('id')} missing {key}")

    def test_cross_tool_entrypoints(self):
        for rel in (
            ".claude/skills/court/SKILL.md",
            ".agents/skills/court/SKILL.md",
            "AGENTS.md",
            "CLAUDE.md",
            "GEMINI.md",
        ):
            self.assertTrue((ROOT / rel).is_file(), "missing " + rel)


class TestEngineCLI(unittest.TestCase):
    def test_plan_twelve(self):
        result = run(
            [COURT_PY, "plan", "--jury", "12", "--standard", "preponderance", "--mode", "legal", "--posture", "informal"]
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("jury of 12", result.stdout)
        self.assertIn("18 sub-agent calls", result.stdout)

    def test_plan_quick(self):
        result = run([COURT_PY, "plan", "--quick"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("jury of 6", result.stdout)

    def test_plan_universal_wording(self):
        result = run([COURT_PY, "plan", "--quick", "--mode", "universal"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("reviewers", result.stdout)
        self.assertIn("synthesis chair", result.stdout)
        self.assertNotIn("jurors", result.stdout)

    def test_init_and_next(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "case.md").write_text(
                "Whether water boils at 100 degrees Celsius at one atmosphere of pressure.\n\n"
                "## Record\n- Real-world physical proposition used as a harness smoke test.\n",
                encoding="utf-8",
            )
            init = run(
                [COURT_PY, "init", "--case-file", "case.md", "--jury", "6", "--standard", "exploratory", "--mode", "universal"],
                cwd=work,
            )
            self.assertEqual(init.returncode, 0, init.stderr)
            self.assertTrue((work / ".court" / "LATEST").is_file())
            nxt = run([COURT_PY, "next"], cwd=work)
            self.assertEqual(nxt.returncode, 0, nxt.stderr)
            self.assertIn("discovery", nxt.stdout)


class TestDocket(unittest.TestCase):
    def _docket(self, mode):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            for sub in ("opening", "rebuttal", "jury", "judge", "briefs"):
                (work / sub).mkdir()
            (work / "briefs" / "discovery-gatekeeper.md").write_text("A brief.\n", encoding="utf-8")
            (work / "case.md").write_text("# Sample matter\n\nA plain record.\n", encoding="utf-8")
            (work / "state.json").write_text(
                json.dumps({"domain_mode": mode, "phase": "judge", "jury_size": 6}), encoding="utf-8"
            )
            (work / "opening" / "prosecution.md").write_text("A memo.\n", encoding="utf-8")
            (work / "opening" / "defense.md").write_text("A memo.\n", encoding="utf-8")
            (work / "rebuttal" / "prosecution.md").write_text("A memo.\n", encoding="utf-8")
            (work / "rebuttal" / "defense.md").write_text("A memo.\n", encoding="utf-8")
            for i in range(1, 7):
                (work / "jury" / ("juror-%02d.md" % i)).write_text("A review.\n", encoding="utf-8")
            (work / "judge" / "judge.md").write_text("A ruling.\n", encoding="utf-8")
            (work / "tally.json").write_text(json.dumps({"verdict": "WARRANTED"}), encoding="utf-8")
            (work / "VERDICT.md").write_text("# Rendered output\n", encoding="utf-8")
            result = run([DOCKET, work])
            self.assertEqual(result.returncode, 0, result.stderr)
            return (work / "docket.html").read_text(encoding="utf-8")

    def test_docket_renders(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "case.md").write_text("# Smoke v. Harness\n\nA plain record entry.\n", encoding="utf-8")
            (work / "state.json").write_text(json.dumps({"phase": "discovery", "jury_size": 6}), encoding="utf-8")
            result = run([DOCKET, work])
            self.assertEqual(result.returncode, 0, result.stderr)
            html = (work / "docket.html").read_text(encoding="utf-8")
            self.assertIn("<!DOCTYPE html>", html)
            self.assertIn("Smoke v. Harness", html)

    def _assert_terms(self, html, present=(), absent=()):
        for term in present:
            self.assertTrue(term in html, "expected %r in docket" % term)
        for term in absent:
            self.assertFalse(term in html, "unexpected %r in docket" % term)

    def test_docket_universal_uses_review_vocabulary(self):
        html = self._docket("universal")
        self._assert_terms(
            html,
            present=("UNIVERSAL RESEARCH &amp; EPISTEMIC REVIEW RECORD", "Review memos", "Independent Reviews", "Synthesis Ruling", "Final Synthesis", "Review Phase"),
            absent=("Briefs of Counsel", "Jury Deliberations", "Judicial Ruling", "Trial Phase", "Final Verdict"),
        )

    def test_docket_legal_keeps_court_vocabulary(self):
        html = self._docket("legal")
        self._assert_terms(
            html,
            present=("THEORETICAL SIMULATION COURT DOCKET", "Briefs of Counsel", "Jury Deliberations", "Judicial Ruling", "Trial Phase", "Final Verdict"),
        )


def _briefs(work, mode):
    """Run a full trial skeleton and return (brief texts, rendered verdict)."""
    (work / "case.md").write_text(
        "Whether the field's current methodology supports the claimed approach.\n\n"
        "## Record\n- Real-world proposition used as an orchestration smoke test.\n",
        encoding="utf-8",
    )
    init = run(
        [COURT_PY, "init", "--case-file", "case.md", "--jury", "6", "--mode", mode,
         "--posture", "formal", "--standard", "exploratory"],
        cwd=work,
    )
    assert init.returncode == 0, init.stderr
    run_dir = work / (work / ".court" / "LATEST").read_text(encoding="utf-8").strip()
    outputs = {
        "discovery": ["discovery/gatekeeper.md"],
        "opening": ["opening/prosecution.md", "opening/defense.md"],
        "rebuttal": ["rebuttal/prosecution.md", "rebuttal/defense.md"],
        "jury": ["jury/juror-%02d.md" % i for i in range(1, 7)],
        "judge": ["judge/judge.md"],
    }
    texts = []
    for phase in outputs:
        result = run([COURT_PY, "prompts", phase], cwd=work)
        assert result.returncode == 0, result.stderr
        texts += [p.read_text(encoding="utf-8") for p in sorted((run_dir / "briefs").glob(phase + "-*.md"))]
        for rel in outputs[phase]:
            target = run_dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("placeholder output", encoding="utf-8")
    rendered = run([COURT_PY, "render"], cwd=work)
    assert rendered.returncode == 0, rendered.stderr
    verdict = (run_dir / "VERDICT.md").read_text(encoding="utf-8")
    return "\n".join(texts), verdict


class TestModeVocabulary(unittest.TestCase):
    def test_universal_briefs_are_field_native(self):
        with tempfile.TemporaryDirectory() as tmp:
            joined, verdict = _briefs(Path(tmp), "universal")
        for expected in ("CRITICAL REVIEW LEAD", "CONSTRUCTIVE SYNTHESIS LEAD", "SYNTHESIS CHAIR & CHIEF REVIEWER"):
            self.assertIn(expected, joined)
        for banned in ("FALSIFICATION COUNSEL", "WARRANT COUNSEL", "Motion to Strike", "Judgment as a Matter"):
            self.assertNotIn(banned, joined)
        self.assertIn("# Epistemic Review Synthesis", verdict)
        for expected in ("Warrant Standard", "Evidence Posture", "Integrity / Consensus Audit"):
            self.assertIn(expected, verdict)
        for banned in ("Burden & Standard", "Record Posture", "JMOL Override"):
            self.assertNotIn(banned, verdict)

    def test_legal_briefs_keep_court_vocabulary(self):
        with tempfile.TemporaryDirectory() as tmp:
            joined, verdict = _briefs(Path(tmp), "legal")
        for expected in ("FALSIFICATION COUNSEL", "WARRANT COUNSEL", "PRESIDING EPISTEMIC & DOMAIN ARBITER", "Motion to Strike"):
            self.assertIn(expected, joined)
        self.assertIn("# Tribunal Verdict", verdict)
        for expected in ("Burden & Standard", "Record Posture", "Gatekeeper / Veto Audit"):
            self.assertIn(expected, verdict)


class TestInstaller(unittest.TestCase):
    def test_dry_run_global(self):
        result = run([ROOT / "install.py", "--tool", "all", "--scope", "global", "--dry-run"])
        self.assertEqual(result.returncode, 0, result.stderr)
        for tool in ("opencode", "claude", "codex"):
            self.assertIn(tool + ":", result.stdout)


if __name__ == "__main__":
    unittest.main()
