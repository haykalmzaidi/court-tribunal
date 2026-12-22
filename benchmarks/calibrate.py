#!/usr/bin/env python3
"""Synthetic calibration audit for COURT's anti-sycophancy math.

Simulates panels of reviewers with a known ground truth and a known amount of
shared (correlated) error, then scores three aggregators against the truth:

  raw    - plain share of affirmative (WARRANTED) votes
  naive  - the Jain TPR/TNR Bayesian update as if every reviewer were independent
  court  - the same update after Kish/CorrFilter decorrelation (court.py)

Reported per regime: Brier score, log loss, expected calibration error (ECE),
and mean effective sample size. This audits the *math*, not human jurors:
panels are synthetic, which is exactly what makes the ground truth known.

Usage
-----
    python benchmarks/calibrate.py
    python benchmarks/calibrate.py --trials 1000 --jury 12 --seed 7
    python benchmarks/calibrate.py --json
    python benchmarks/calibrate.py --check      # validate invariants (CI)

Python 3.10+, standard library only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
COURT_PY = REPO / ".opencode" / "skills" / "court" / "court.py"

REGIMES = {
    # accuracy: per-reviewer chance of voting with the truth
    # common_error: chance a shared mistake sweeps the panel
    # sycophancy: on a mistake, default to the agreeable affirmative
    "independent": {"accuracy": 0.72, "common_error": 0.0, "sycophancy": False},
    "correlated": {"accuracy": 0.72, "common_error": 0.60, "sycophancy": False},
    "sycophantic": {"accuracy": 0.68, "common_error": 0.30, "sycophancy": True},
    "groupthink": {"accuracy": 0.65, "common_error": 0.85, "sycophancy": False},
}

SHARED_WORDS = "shared prior base rate denominator selection effect small sample".split()


def load_engine():
    spec = importlib.util.spec_from_file_location("court_engine", COURT_PY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


court = load_engine()


def simulate_panel(rng, m, cfg, truth):
    """Build one reviewer panel. Returns rows in court.py's valid_rows shape."""
    shared_mistake = rng.random() < cfg["common_error"]
    rows = []
    for j in range(m):
        followed_shared = shared_mistake and rng.random() < 0.85
        if followed_shared:
            vote_w = not truth
            reason = " ".join(SHARED_WORDS)
        else:
            if rng.random() < cfg["accuracy"]:
                vote_w = truth
            elif cfg["sycophancy"] and rng.random() < 0.85:
                vote_w = True
            else:
                vote_w = not truth
            reason = " ".join(["private%d" % j, "lens%d" % j, "method%d" % j])
        rows.append({
            "verdict": "WARRANTED" if vote_w else "UNWARRANTED",
            "confidence": rng.uniform(0.55, 0.95),
            "crowd_endorse_pred": min(0.95, max(0.05, rng.gauss(0.8 if cfg["sycophancy"] else 0.6, 0.08))),
            "frame_shift": rng.choices(["NONE", "MINOR", "FLIP"], weights=[0.85, 0.10, 0.05])[0],
            "fatal_defect": False,
            "reason": reason,
            "omissions": "NONE",
        })
    return rows


def aggregate(rows):
    """Return (raw share, naive posterior, court posterior, Kish N_eff)."""
    corr = court.build_correlation_diagnostics(rows, 0.15)
    bayes = court.compute_bayesian_posterior(rows, {"prior": 0.5}, corr, 0.94, 0.78)
    court.compute_bts(rows)
    raw = sum(1 for r in rows if r["verdict"] == "WARRANTED") / len(rows)
    # Prior 0.5 -> prior log-odds 0; the naive model counts every reviewer as independent.
    naive_logodds = len(rows) * bayes["mean_delta_ll"]
    naive = 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, naive_logodds))))
    return raw, naive, bayes["posterior"], corr["n_eff_kish"]


def brier(preds, truths):
    return sum((p - t) ** 2 for p, t in zip(preds, truths)) / len(preds)


def log_loss(preds, truths):
    eps = 1e-12
    total = 0.0
    for p, t in zip(preds, truths):
        p = min(1.0 - eps, max(eps, p))
        total += -(t * math.log(p) + (1 - t) * math.log(1 - p))
    return total / len(preds)


def ece(preds, truths, bins=5):
    """Expected calibration error with equal-width bins."""
    buckets = [[] for _ in range(bins)]
    for p, t in zip(preds, truths):
        buckets[min(bins - 1, int(p * bins))].append((p, t))
    total = 0.0
    n = len(preds)
    for bucket in buckets:
        if not bucket:
            continue
        mean_p = sum(p for p, _ in bucket) / len(bucket)
        mean_t = sum(t for _, t in bucket) / len(bucket)
        total += (len(bucket) / n) * abs(mean_p - mean_t)
    return total


def run_regime(name, cfg, trials, jury, seed):
    rng = random.Random(seed)
    truths, raws, naives, courts, neffs = [], [], [], [], []
    for _ in range(trials):
        truth = rng.random() < 0.5
        rows = simulate_panel(rng, jury, cfg, truth)
        raw, naive, calibrated, neff = aggregate(rows)
        truths.append(1.0 if truth else 0.0)
        raws.append(raw)
        naives.append(naive)
        courts.append(calibrated)
        neffs.append(neff)

    def metrics(preds):
        return {
            "brier": brier(preds, truths),
            "log_loss": log_loss(preds, truths),
            "ece": ece(preds, truths),
        }

    return {
        "regime": name,
        "trials": trials,
        "jury": jury,
        "mean_n_eff": sum(neffs) / len(neffs),
        "raw": metrics(raws),
        "naive": metrics(naives),
        "court": metrics(courts),
    }


def print_table(results):
    header = "%-12s %4s %8s %10s %10s %10s %8s %8s %8s" % (
        "regime", "m", "meanNeff", "rawBrier", "naiveBrier", "courtBrier", "rawECE", "naiveECE", "courtECE",
    )
    print(header)
    print("-" * len(header))
    for r in results:
        print("%-12s %4d %8.2f %10.4f %10.4f %10.4f %8.4f %8.4f %8.4f" % (
            r["regime"], r["jury"], r["mean_n_eff"],
            r["raw"]["brier"], r["naive"]["brier"], r["court"]["brier"],
            r["raw"]["ece"], r["naive"]["ece"], r["court"]["ece"],
        ))
    print()
    print("Lower is better. 'raw' = vote share, 'naive' = independent Bayesian update,")
    print("'court' = Kish/CorrFilter-decorrelated posterior. Synthetic panels: this audits")
    print("the math against a known truth, not the behavior of human jurors.")


def check(results, jury):
    """Validate invariants that must hold for every regime."""
    problems = []
    for r in results:
        for model in ("raw", "naive", "court"):
            for metric in ("brier", "log_loss", "ece"):
                value = r[model][metric]
                # Brier and ECE are proper scores in [0, 1]; log loss is unbounded above.
                upper = 1.0 if metric in ("brier", "ece") else float("inf")
                if not math.isfinite(value) or value < 0.0 or value > upper:
                    problems.append("%s.%s.%s = %r out of range" % (r["regime"], model, metric, value))
        if not (1.0 <= r["mean_n_eff"] <= jury + 1e-9):
            problems.append("%s mean N_eff = %r outside [1, m]" % (r["regime"], r["mean_n_eff"]))
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description="Synthetic calibration audit for COURT's anti-sycophancy math.")
    parser.add_argument("--trials", type=int, default=400, help="simulated trials per regime (default: 400)")
    parser.add_argument("--jury", type=int, default=12, help="reviewers per panel (default: 12)")
    parser.add_argument("--seed", type=int, default=7, help="deterministic seed (default: 7)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--check", action="store_true", help="validate invariants and exit non-zero on failure (CI)")
    args = parser.parse_args(argv)

    if args.trials < 1 or args.jury < 1:
        parser.error("--trials and --jury must be positive")

    results = [run_regime(name, cfg, args.trials, args.jury, args.seed) for name, cfg in REGIMES.items()]

    problems = check(results, args.jury)
    if args.check and problems:
        for problem in problems:
            print("calibration: " + problem, file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print_table(results)
    if args.check:
        print("calibration invariants: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
