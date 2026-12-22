"""Tests for the workflow commands: model roster, outcome ledger, and CI gate.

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
COURT_PY = ROOT / ".opencode" / "skills" / "court" / "court.py"


def run(args, cwd=ROOT):
    return subprocess.run(
        [sys.executable, *map(str, args)],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=120,
    )


def make_run(work, name="20260101-000000", verdict="UNWARRANTED", posterior=0.3):
    run_dir = work / ".court" / name
    run_dir.mkdir(parents=True)
    (work / ".court" / "LATEST").write_text(str(Path(".court") / name), encoding="utf-8")
    state = {"dir": str(Path(".court") / name), "jury": [], "jury_size": 6, "seed": 1}
    (run_dir / "state.json").write_text(json.dumps(state), encoding="utf-8")
    tally = {"verdict": verdict, "bayesian": {"posterior": posterior}}
    (run_dir / "tally.json").write_text(json.dumps(tally), encoding="utf-8")
    return run_dir


class TestModelRoster(unittest.TestCase):
    def test_init_spreads_models_and_roster_reports_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "case.md").write_text("Whether a real proposition holds.\n", encoding="utf-8")
            init = run(
                [COURT_PY, "init", "--case-file", "case.md", "--jury", "6", "--mode", "universal",
                 "--models", "claude,gpt,gemini"],
                cwd=work,
            )
            self.assertEqual(init.returncode, 0, init.stderr)
            run_dir = work / (work / ".court" / "LATEST").read_text(encoding="utf-8").strip()
            state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["model_roster"], ["claude", "gpt", "gemini"])
            assigned = [j.get("assigned_model") for j in state["jury"]]
            self.assertEqual(len(assigned), 6)
            for family in ("claude", "gpt", "gemini"):
                self.assertEqual(assigned.count(family), 2, family)

            roster = run([COURT_PY, "roster"], cwd=work)
            self.assertEqual(roster.returncode, 0, roster.stderr)
            self.assertIn("across 3 model family", roster.stdout)
            self.assertIn("claude", roster.stdout)

    def test_init_without_models_uses_harness_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "case.md").write_text("Whether a real proposition holds.\n", encoding="utf-8")
            init = run([COURT_PY, "init", "--case-file", "case.md", "--jury", "3", "--mode", "universal"], cwd=work)
            self.assertEqual(init.returncode, 0, init.stderr)
            run_dir = work / (work / ".court" / "LATEST").read_text(encoding="utf-8").strip()
            state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["model_roster"], [])
            self.assertTrue(all("assigned_model" not in j for j in state["jury"]))
            roster = run([COURT_PY, "roster"], cwd=work)
            self.assertIn("harness default", roster.stdout)


class TestOutcomeLedger(unittest.TestCase):
    def test_record_then_calibrate(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            make_run(work, verdict="WARRANTED", posterior=0.8)
            rec = run([COURT_PY, "outcome", "--run", "20260101-000000", "--truth", "true"], cwd=work)
            self.assertEqual(rec.returncode, 0, rec.stderr)
            rows = json.loads((work / ".court" / "outcomes.json").read_text(encoding="utf-8"))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["truth"], 1)
            self.assertEqual(rows[0]["verdict"], "WARRANTED")

            report = run([COURT_PY, "calibration"], cwd=work)
            self.assertEqual(report.returncode, 0, report.stderr)
            self.assertIn("1 labeled run", report.stdout)
            self.assertIn("Brier score", report.stdout)

    def test_same_run_is_updated_not_duplicated(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            make_run(work)
            first = run([COURT_PY, "outcome", "--run", "20260101-000000", "--truth", "false"], cwd=work)
            second = run([COURT_PY, "outcome", "--run", "20260101-000000", "--truth", "true"], cwd=work)
            self.assertEqual(first.returncode, 0)
            self.assertEqual(second.returncode, 0)
            rows = json.loads((work / ".court" / "outcomes.json").read_text(encoding="utf-8"))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["truth"], 1)

    def test_calibration_without_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run([COURT_PY, "calibration"], cwd=Path(tmp))
            self.assertEqual(report.returncode, 0, report.stderr)
            self.assertIn("no labeled outcomes yet", report.stdout)

    def test_outcome_requires_a_tally(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / ".court" / "20260101-000000").mkdir(parents=True)
            result = run([COURT_PY, "outcome", "--run", "20260101-000000", "--truth", "true"], cwd=work)
            self.assertEqual(result.returncode, 1)
            self.assertIn("no tally.json", result.stderr)


class TestGate(unittest.TestCase):
    def test_fails_on_listed_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            make_run(work, verdict="UNWARRANTED", posterior=0.3)
            result = run([COURT_PY, "gate", "--fail-on", "UNWARRANTED"], cwd=work)
            self.assertEqual(result.returncode, 2)
            self.assertIn("gate: FAIL", result.stdout)

    def test_passes_when_verdict_not_listed(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            make_run(work, verdict="WARRANTED", posterior=0.8)
            result = run([COURT_PY, "gate", "--fail-on", "UNWARRANTED"], cwd=work)
            self.assertEqual(result.returncode, 0)
            self.assertIn("gate: PASS", result.stdout)

    def test_min_posterior_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            make_run(work, verdict="WARRANTED", posterior=0.4)
            blocked = run([COURT_PY, "gate", "--min-posterior", "0.6"], cwd=work)
            allowed = run([COURT_PY, "gate", "--min-posterior", "0.2"], cwd=work)
            self.assertEqual(blocked.returncode, 2)
            self.assertEqual(allowed.returncode, 0)


if __name__ == "__main__":
    unittest.main()
