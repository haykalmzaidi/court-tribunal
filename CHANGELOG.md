# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows [Semantic Versioning](https://semver.org/).

## [2.0.0] - 2026-12-22

### Added

- **Model roster** (`init --models`, `court.py roster`): balanced round-robin assignment of panel seats across model families, recorded in state and injected into jury briefs for harnesses that support per-subagent models.
- **Outcome ledger** (`court.py outcome`, `court.py calibration`): record a run's real-world truth and get Brier score, posterior/verdict accuracy, and a reliability table over time - the path from a synthetic benchmark to a real labeled calibration set.
- **Decision gate** (`court.py gate`): CI-friendly exit code 2 when a verdict is in `--fail-on` or the posterior is below `--min-posterior`.
- **RoPoLL-style robust evidence center** (`tally.json` + `VERDICT.md`): median and trimmed-mean log-odds delta plus a robust posterior, giving the tally a 1/2 breakdown point against one-sided outlier reviewers alongside the calibrated mean.
- **`court.py verify-sources`**: a deterministic provenance audit of `blueprint.json` (required source fields, duplicate/non-web URLs, methodology lists, disclosed `[UNVERIFIED-NO-WEB]` gaps), with an explicit `--fetch` opt-in for live URL reachability. It is the engine's only network path and is off by default.
- **Competitive landscape** (`docs/COMPETITIVE-LANDSCAPE.md`): live GitHub verification of 61 named rivals (60 resolved), hosted councils, and the 2026 aggregation literature, with a front-by-front scoreboard.
- **Math calibration suite** (`tests/test_calibration.py`): known-answer and invariance tests for Jacobi eigenvalues, Kish `N_eff`/eigen rank/CorrFilter, Prelec BTS, Jain asymmetric TPR/TNR posterior, and ballot parsing.
- **Synthetic calibration benchmark** (`benchmarks/calibrate.py`): deterministic ground-truth panels comparing raw voting, naive Bayes, and the decorrelated posterior (Brier, log loss, ECE), with CI invariant checks.
- **Model-diversity hint**: the Discovery panel schema now emits a `model_family_hint` per seat, and the skill instructs agents to spread jurors across model families when the harness allows per-subagent models.
- **Universal domain engine**: the same tribunal spans law, science, mathematics, linguistics, history, medicine, engineering, economics, and applied trades.
- **Web-researched discovery blueprint** (`blueprint.json`) with explicit `[UNVERIFIED-NO-WEB]` gaps instead of training-prior guesses.
- **Dynamic jury synthesis** (`panel.json`) from epistemic archetypes bound to case-specific specialties.
- **Open-research mode** (`--mode universal --inquiry open_research`) with sub-claim/moderator mapping, cross-discipline evidence bridges, construct-match audits, and `CONDITIONAL_SYNTHESIS`.
- **Adaptive posture** (`--posture auto|formal|informal`) with Simulated Court Registrar and Simulated Bilateral Counsel for unrepresented users.
- **Calibrated tally**: Kish effective sample size, eigen-effective rank, CorrFilter support ratio, Jain asymmetric TPR/TNR log-odds, Prelec Bayesian Truth Serum, framing-drift and fatal-defect audits, minority veto, and JMOL.
- **Offline docket** (`docket_gen.py`): a self-contained, accessible HTML mirror of every run.
- **Multi-tool packaging**: Agent Skills entrypoints for Claude Code and Codex, Cursor rule, Copilot instructions, Gemini CLI context, `install.py`, stdlib test suite, and CI.

### Changed

- Five-phase adversarial pipeline (discovery → opening → rebuttal → jury → judge) with wave-based sub-agent scheduling.
- **Mode-aware vocabulary**: legal runs keep the tribunal framing; universal runs use field-native roles and labels across briefs, `VERDICT.md`, and `docket.html` (Reviewer / Synthesis Chair / Review Record, Warrant Standard, Evidence Posture, Integrity Audit).
- **Anti-hardcoding generalization audit** in universal briefs: hardcoded constants, memorized rule tables, and special-cased logic are treated as defects where the field expects a derived general mechanism.
- MIT license now carries the upstream court-skill notice alongside the COURT authors.

### Fixed

- Removed a shadowed duplicate `resolve_posture` definition in `court.py` (no behavior change).
- `render` no longer assumes the legal-mode vocabulary when composing the verdict header.

### Lineage

Descends from the MIT-licensed [court-skill](https://github.com/alexyc9381/court-skill) by Alex Chen (@nocodealex).
