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


class TestInstaller(unittest.TestCase):
    def test_dry_run_global(self):
        result = run([ROOT / "install.py", "--tool", "all", "--scope", "global", "--dry-run"])
        self.assertEqual(result.returncode, 0, result.stderr)
        for tool in ("opencode", "claude", "codex"):
            self.assertIn(tool + ":", result.stdout)


if __name__ == "__main__":
    unittest.main()
