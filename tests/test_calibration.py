"""Known-answer and invariance tests for COURT's calibration math.

These audit the mathematical claims in ``court.py`` (Kish N_eff, eigen rank,
CorrFilter, Prelec BTS, Jain asymmetric TPR/TNR log-odds) rather than the
CLI plumbing covered by ``test_smoke.py``.

Run from the repository root:

    python -m unittest discover -s tests -v
"""
import importlib.util
import math
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COURT_PY = ROOT / ".opencode" / "skills" / "court" / "court.py"


def _load_engine():
    spec = importlib.util.spec_from_file_location("court_engine", COURT_PY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


court = _load_engine()


def row(
    verdict="WARRANTED",
    confidence=0.8,
    crowd=0.6,
    frame_shift="NONE",
    fatal_defect=False,
    reason="base rate denominator",
    omissions="NONE",
):
    return {
        "verdict": verdict,
        "confidence": confidence,
        "crowd_endorse_pred": crowd,
        "frame_shift": frame_shift,
        "fatal_defect": fatal_defect,
        "reason": reason,
        "omissions": omissions,
    }


def corr(rows, rho_floor=0.15):
    return court.build_correlation_diagnostics(rows, rho_floor)


def bayes(rows, tpr=0.94, tnr=0.78, prior=0.5):
    return court.compute_bayesian_posterior(rows, {"prior": prior}, corr(rows), tpr, tnr)


class TestJacobiEigenvalues(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(court._jacobi_eigenvalues([]), [])

    def test_identity(self):
        self.assertEqual(court._jacobi_eigenvalues([[1, 0], [0, 1]]), [1, 1])

    def test_two_by_two(self):
        values = court._jacobi_eigenvalues([[1.0, 0.5], [0.5, 1.0]])
        self.assertAlmostEqual(values[0], 1.5, places=8)
        self.assertAlmostEqual(values[1], 0.5, places=8)

    def test_equicorrelation_known_eigenvalues(self):
        # Equicorrelation matrix: eigenvalues (1-r) x (n-1) and 1+(n-1)r.
        r = 0.3
        n = 4
        matrix = [[1.0 if i == j else r for j in range(n)] for i in range(n)]
        values = court._jacobi_eigenvalues(matrix)
        expected = [1.0 + (n - 1) * r] + [1.0 - r] * (n - 1)
        for got, want in zip(values, expected):
            self.assertAlmostEqual(got, want, places=8)
        self.assertAlmostEqual(sum(values), n, places=8)

    def test_non_negative_for_psd(self):
        matrix = [[1.0, 0.2, 0.3], [0.2, 1.0, 0.1], [0.3, 0.1, 1.0]]
        self.assertTrue(all(v >= 0.0 for v in court._jacobi_eigenvalues(matrix)))


class TestCorrelationDiagnostics(unittest.TestCase):
    def test_empty_panel(self):
        d = corr([])
        self.assertEqual(d["n_valid"], 0)
        self.assertEqual(d["n_eff_kish"], 0.0)

    def test_single_reviewer(self):
        d = corr([row()])
        self.assertEqual(d["n_eff_kish"], 1.0)
        self.assertEqual(d["n_eff_eigen"], 1.0)
        self.assertEqual(d["corr_filter"]["WARRANTED"], 1.0)

    def test_identical_reasoning_collapses_to_one(self):
        rows = [row(reason="same exact words repeated here") for _ in range(6)]
        d = corr(rows)
        self.assertGreater(d["rho_bar"], 0.9)
        self.assertLess(d["n_eff_kish"], 1.5)
        self.assertLess(d["n_eff_eigen"], 1.5)
        # A unanimous, fully redundant bloc carries the weight of one vote.
        self.assertLess(d["corr_filter"]["WARRANTED"], 1.1)

    def test_diverse_reasoning_increases_effective_size(self):
        identical = corr([row(reason="same exact words repeated here") for _ in range(6)])
        words = ["zebra", "quartz", "nimbus", "xylophone", "fjord", "kelp"]
        diverse_rows = [
            row(reason=" ".join([w, w + "x"]), verdict=("WARRANTED" if i % 2 == 0 else "UNWARRANTED"))
            for i, w in enumerate(words)
        ]
        diverse = corr(diverse_rows)
        self.assertGreater(diverse["n_eff_kish"], identical["n_eff_kish"])
        self.assertLessEqual(diverse["n_eff_kish"], 6.0 + 1e-9)

    def test_bounds(self):
        panels = {
            "unanimous": [row() for _ in range(8)],
            "mixed": [row(verdict=v) for v in ["WARRANTED", "UNWARRANTED"] * 4],
            "all_rejected": [row(verdict="UNWARRANTED") for _ in range(5)],
            "single": [row()],
        }
        for name, rows in panels.items():
            d = corr(rows)
            with self.subTest(panel=name):
                self.assertGreaterEqual(d["n_eff_kish"], 1.0 - 1e-9)
                self.assertLessEqual(d["n_eff_kish"], len(rows) + 1e-9)
                self.assertLessEqual(d["n_eff_eigen"], len(rows) + 1e-9)
                self.assertLessEqual(d["rho_bar"], 1.0)
                self.assertGreaterEqual(d["rho_bar"], -1.0)

    def test_absent_category_is_zero(self):
        d = corr([row(verdict="WARRANTED") for _ in range(3)])
        self.assertEqual(d["corr_filter"]["UNWARRANTED"], 0.0)


class TestBayesianTruthSerum(unittest.TestCase):
    def test_empty(self):
        out = court.compute_bts([])
        self.assertEqual(out["info_warranted"], 0.0)

    def test_unanimous_surprising_panel_scores_higher(self):
        low_expectation = court.compute_bts([row(crowd=0.1) for _ in range(6)])
        high_expectation = court.compute_bts([row(crowd=0.9) for _ in range(6)])
        self.assertGreater(low_expectation["info_warranted"], high_expectation["info_warranted"])
        self.assertGreater(high_expectation["info_warranted"], 0.0)

    def test_balanced_panel_matching_expectation_is_neutral(self):
        rows = [row(verdict="WARRANTED", crowd=0.5), row(verdict="UNWARRANTED", crowd=0.5)] * 3
        out = court.compute_bts(rows)
        self.assertAlmostEqual(out["info_warranted"], 0.0, places=6)
        self.assertAlmostEqual(out["info_rejected"], 0.0, places=6)

    def test_sycophancy_gap_is_prediction_minus_actual(self):
        out = court.compute_bts([row(crowd=0.7) for _ in range(4)])
        self.assertAlmostEqual(out["sycophancy_gap"], 0.7 - 1.0, places=4)

    def test_scores_written_to_rows(self):
        rows = [row() for _ in range(3)]
        out = court.compute_bts(rows)
        self.assertTrue(all("bts_score" in r for r in rows))
        self.assertTrue(math.isfinite(out["mean_bts_score"]))


class TestBayesianPosterior(unittest.TestCase):
    def test_no_reviews_returns_prior(self):
        out = court.compute_bayesian_posterior([], {"prior": 0.4}, corr([]), 0.94, 0.78)
        self.assertEqual(out["posterior"], 0.4)

    def test_monotonic_in_vote_direction(self):
        affirm = bayes([row(verdict="WARRANTED") for _ in range(6)])
        mixed = bayes([row(verdict="WARRANTED") for _ in range(3)] + [row(verdict="UNWARRANTED") for _ in range(3)])
        reject = bayes([row(verdict="UNWARRANTED") for _ in range(6)])
        self.assertGreater(affirm["posterior"], mixed["posterior"])
        self.assertGreater(mixed["posterior"], reject["posterior"])
        self.assertGreater(affirm["posterior"], 0.5)
        self.assertLess(reject["posterior"], 0.5)

    def test_asymmetric_correction_penalizes_low_specificity(self):
        rows = [row(verdict="WARRANTED") for _ in range(6)]
        optimistic = court.compute_bayesian_posterior(rows, {"prior": 0.5}, corr(rows), 0.94, 0.94)
        realistic = court.compute_bayesian_posterior(rows, {"prior": 0.5}, corr(rows), 0.94, 0.78)
        self.assertGreater(optimistic["posterior"], realistic["posterior"])
        self.assertAlmostEqual(realistic["lr_plus"], 0.94 / 0.22, places=3)

    def test_frame_flip_reduces_warrant(self):
        stable = bayes([row(verdict="WARRANTED", frame_shift="NONE") for _ in range(6)])
        flipped = bayes([row(verdict="WARRANTED", frame_shift="FLIP") for _ in range(6)])
        self.assertGreater(stable["posterior"], flipped["posterior"])

    def test_confidence_scales_evidence(self):
        low = bayes([row(verdict="WARRANTED", confidence=0.55) for _ in range(6)])
        high = bayes([row(verdict="WARRANTED", confidence=0.95) for _ in range(6)])
        self.assertGreater(high["posterior"], low["posterior"])

    def test_conditional_is_neutral(self):
        out = bayes([row(verdict="CONDITIONAL") for _ in range(6)])
        self.assertAlmostEqual(out["posterior"], 0.5, places=4)

    def test_insufficient_record_fails_affirmative_burden(self):
        out = bayes([row(verdict="INSUFFICIENT_RECORD") for _ in range(6)])
        self.assertLess(out["posterior"], 0.5)

    def test_posterior_bounds(self):
        panels = [
            [row()],
            [row(verdict="UNWARRANTED", frame_shift="FLIP", confidence=0.99) for _ in range(12)],
            [row(verdict="WARRANTED", confidence=0.99) for _ in range(12)],
        ]
        for rows in panels:
            out = bayes(rows)
            self.assertGreater(out["posterior"], 0.0)
            self.assertLess(out["posterior"], 1.0)

    def test_robust_center_resists_an_outlier(self):
        aligned = [row(verdict="WARRANTED", confidence=0.8) for _ in range(5)]
        outlier = row(verdict="UNWARRANTED", confidence=0.99)
        out = bayes(aligned + [outlier])
        self.assertGreater(out["median_delta_ll"], out["mean_delta_ll"])
        self.assertGreater(out["posterior_robust"], out["posterior"])

    def test_robust_center_matches_mean_when_symmetric(self):
        rows = [row(verdict=v, confidence=0.8) for v in ["WARRANTED"] * 3 + ["UNWARRANTED"] * 3]
        out = bayes(rows)
        self.assertAlmostEqual(out["median_delta_ll"], out["mean_delta_ll"], places=4)

    def test_robust_center_without_reviews_is_prior(self):
        out = court.compute_bayesian_posterior([], {"prior": 0.4}, corr([]), 0.94, 0.78)
        self.assertEqual(out["posterior_robust"], 0.4)


class TestVoteParsing(unittest.TestCase):
    BALLOT = """VERDICT: WARRANTED
CONFIDENCE: 0.82
CROWD_ENDORSE_PRED: 0.71
FRAME_SHIFT: MINOR
FATAL_DEFECT: NO
OMISSIONS: missing denominator
REASON: base rate ignored
DECIDING_FACT: table 2 of the record
FALSIFICATION_CRITERION: a replication with N=400"""

    def test_full_ballot(self):
        vote = court.parse_vote(self.BALLOT)
        self.assertEqual(vote["verdict"], "WARRANTED")
        self.assertAlmostEqual(vote["confidence"], 0.82)
        self.assertAlmostEqual(vote["crowd_endorse_pred"], 0.71)
        self.assertEqual(vote["frame_shift"], "MINOR")
        self.assertFalse(vote["fatal_defect"])
        self.assertEqual(vote["omissions"], "missing denominator")
        self.assertIn("replication", vote["flip"])

    def test_guilty_synonyms(self):
        self.assertEqual(court.parse_vote("VERDICT: GUILTY")["verdict"], "UNWARRANTED")
        self.assertEqual(court.parse_vote("VERDICT: NOT GUILTY")["verdict"], "WARRANTED")
        self.assertEqual(court.parse_vote("VERDICT: PARTIALLY SUPPORTED")["verdict"], "CONDITIONAL")

    def test_missing_verdict_returns_none(self):
        self.assertIsNone(court.parse_vote("CONFIDENCE: 0.9"))
        self.assertIsNone(court.parse_vote(""))

    def test_probabilities_are_clamped(self):
        vote = court.parse_vote("VERDICT: WARRANTED\nCONFIDENCE: 130%\nCROWD_ENDORSE_PRED: 0")
        self.assertEqual(vote["confidence"], 0.99)
        self.assertEqual(vote["crowd_endorse_pred"], 0.01)

    def test_fatal_defect_yes(self):
        self.assertTrue(court.parse_vote("VERDICT: WARRANTED\nFATAL_DEFECT: YES - contradiction")["fatal_defect"])

    def test_parse_prob(self):
        self.assertAlmostEqual(court._parse_prob("82%", 0.0, 1.0, 0.5), 0.82)
        self.assertAlmostEqual(court._parse_prob("0.82", 0.0, 1.0, 0.5), 0.82)
        self.assertEqual(court._parse_prob("", 0.0, 1.0, 0.5), 0.5)
        self.assertEqual(court._parse_prob("n/a", 0.0, 1.0, 0.5), 0.5)


class TestBenchmark(unittest.TestCase):
    def test_benchmark_invariants(self):
        script = ROOT / "benchmarks" / "calibrate.py"
        result = subprocess.run(
            [sys.executable, str(script), "--trials", "40", "--seed", "3", "--check"],
            capture_output=True,
            text=True,
            timeout=180,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("calibration invariants: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
