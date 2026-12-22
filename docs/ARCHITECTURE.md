# Architecture

COURT is a **prompt-orchestration skill with a deterministic bookkeeping engine**. The host agent (OpenCode, Claude Code, Codex, ...) does the reasoning and spawns the sub-agents; `court.py` owns the trial state, writes every brief, validates completion, computes the calibration, and renders the verdict. The engine never calls a model API and never argues a side.

```
user input
   │
   ▼
[agent] neutralizes the whole conversation into .court/case.md
   │
   ▼
court.py init ──► .court/<run-id>/{state.json, case.md}
   │
   ▼
court.py next ──► discovery briefs ─► sub-agents ─► blueprint.json + panel.json
   │
   ├─► opening briefs  ─► prosecution.md + defense.md
   ├─► rebuttal briefs ─► prosecution.md + defense.md
   ├─► jury briefs     ─► juror-01.md … juror-NN.md
   └─► tally ─────────► tally.json
          judge brief  ─► judge.md
   │
   ▼
court.py render ──► VERDICT.md (+ docket_gen.py ──► docket.html)
```

## Components

| File | Role |
|------|------|
| `.opencode/skills/court/SKILL.md` | The protocol the agent follows: mode detection, case neutralization, phase handling, clerk rules |
| `.opencode/commands/court.md` | Standing directives for the `/court` invocation |
| `.opencode/commands/LOBBY.MD` | Simulation scope, theoretical-output mandate, docket formatting rules |
| `.opencode/skills/court/court.py` | Trial engine (stdlib only) |
| `.opencode/skills/court/jurors.json` | Epistemic archetypes, knowledge taxonomy, synthesis rules |
| `.court/docket_gen.py` | Offline HTML renderer for a run folder (stdlib only) |
| `benchmarks/calibrate.py` | Synthetic ground-truth audit of the correlation/Bayes/BTS math |
| `tests/test_calibration.py` | Known-answer and invariance tests for that math |
| `AGENTS.md` | Always-on agent rules shared by every tool |
| `install.py` | Copies the complete skill into a tool's skill directory |

## Run lifecycle

`init` creates `.court/<YYYYMMDD-HHMMSS>/`, writes `case.md` and `state.json`, and points `.court/LATEST` at the run. Every later command reads `LATEST`.

Phases are strictly ordered: **discovery (1) → opening (2) → rebuttal (2) → jury (N) → judge (1)**. `jobs(state, phase)` enumerates the expected outputs, `missing()` checks them, and `done()` decides whether a job is complete. `next` refuses to advance while anything in the current phase is missing.

## Inside `court.py`

| Area | Functions | What they do |
|------|-----------|--------------|
| State | `run_dir`, `load_state`, `save_state`, `jury_size` | Resolve the active run and persist JSON state |
| Panel | `normalize_juror_entry`, `load_panel_file`, `sync_dynamic_panel`, `sync_dynamic_blueprint` | Bind the synthesized panel/blueprint into state, with seeded fallbacks |
| Scheduling | `jobs`, `done`, `missing` | Enumerate expected brief outputs and detect gaps |
| Detection | `detect_domain_mode`, `detect_inquiry_type`, `detect_posture`, `resolve_*` | Route legal vs. universal, adjudication vs. open research, formal vs. informal; explicit flags win |
| Briefs | `brief_text` | Fill per-phase prompt templates for each job |
| Voting | `parse_vote` | Extract the nine structured juror fields from free-form output |
| Correlation | `build_correlation_diagnostics`, `_tokenize_reasoning`, `_jacobi_eigenvalues` | Reason-overlap matrix → mean ρ → Kish N_eff, eigen-effective rank, CorrFilter α(S) |
| Bayes | `compute_bayesian_posterior` | Asymmetric TPR/TNR log-odds update over the jury |
| BTS | `compute_bts` | Prelec Bayesian Truth Serum for crowd-sycophancy detection |
| Tally | `tally`, `verdict_line` | Combine counts, correlation, Bayes, BTS, minority veto, JMOL |
| Render | `render` | Write `VERDICT.md` from the case, tally, and judge ruling |
| CLI | `cmd_plan`, `cmd_init`, `cmd_prompts`, `cmd_check`, `cmd_next`, `cmd_tally`, `cmd_render` | Argparse subcommands |

## Data contracts

- **`state.json`** - run directory, seed, jury size, requested/resolved standard, posture, domain mode, inquiry type, discipline, blueprint status, `tpr`/`tnr`/`rho_floor`, and the bound `jury` array. The engine is tolerant of extra keys.
- **`panel.json`** - an array of juror objects: `name`, `archetype`, `domain`, `lens`, `falsification_focus` (plus optional `method`, `mandatory_checks`).
- **`blueprint.json`** - the web-researched domain methodology produced in Discovery: governing standards, role mapping, procedures, quantitative and qualitative criteria, failure modes, and `[UNVERIFIED-NO-WEB]` caveats.
- **`tally.json`** - `verdict`, `standard`, `threshold`, `counts`, `correlation`, `bayesian`, `bts`, `gatekeeping`, and per-juror rows.
- **`VERDICT.md`** - the human-readable ruling: proposition, burden and standard, calibration table, jury vote table, and the Arbiter's sections.

Plain files are the source of truth. JSON is read defensively; a malformed artifact surfaces as an explicit notice instead of silently passing.

## `docket_gen.py`

A dependency-free renderer that turns one run folder into a single self-contained `docket.html`:

1. Walks the folder and classifies records by phase.
2. Reads text defensively (UTF-8 → CP1252 → replacement) and skips binary files with a notice.
3. Sanitizes AI/LaTeX/ANSI artifacts (`clean_ai_artifacts`) so verdicts read as prose, not raw markup.
4. Renders Markdown (headings, tables, lists, blockquotes, code) and JSON (tables, schedules, lists) into escaped, accessible HTML.
5. Embeds everything - no `fetch`, no CDN, no external fonts - so it works from `file://` offline.

The CSS is deliberately austere: black ink on white paper, serif type, square corners, no color or animation - a court document, not a dashboard.

## Portability layer

- **Canonical skill:** `.opencode/skills/court/` (complete engine).
- **Thin entrypoints:** `.claude/skills/court/SKILL.md`, `.agents/skills/court/SKILL.md` - one-page pointers to the canonical folder, so each tool can discover the skill without duplicating 100 KB of engine in git.
- **Instructions:** `AGENTS.md` is the source; `CLAUDE.md` and `GEMINI.md` import it.
- **Collision handling:** OpenCode reads both `.agents/skills` and `.opencode/skills`; its documented precedence gives `.opencode/skills` the win, so the pointer never shadows the real skill.
- **Standalone installs:** `install.py` copies the complete folder, so a global install has no dependency on this repository layout.

## Design constraints

1. **Standard library only.** No pip installs, no API keys; the engine is offline by default, with the single opt-in network path being `verify-sources --fetch`.
2. **Plain files as truth.** Every artifact is human-readable and inspectable; HTML is a derived sidecar.
3. **Deterministic where possible.** Seeds, explicit standards, and stable phase ordering make runs reproducible.
4. **The agent argues; the engine counts.** No phase can be advanced by narrative alone - the expected files must exist.
5. **No fabrication.** Missing facts stay marked as missing; web-unverified rules stay tagged `[UNVERIFIED-NO-WEB]`.

## Mode-aware vocabulary

`--mode legal` keeps the tribunal's own language (counsel, juror, arbiter, verdict). `--mode universal` renders the same pipeline in the field's language:

- briefs assign a **Critical Review Lead**, **Constructive Synthesis Lead**, **Review Panel**, and **Synthesis Chair**;
- `VERDICT.md` reports a **Warrant Standard**, **Evidence Posture**, and **Integrity / Consensus Audit**;
- `docket_gen.py` maps legal phase and role labels to review equivalents at render time.

Internal job ids and file names (`opening/prosecution.md`, `jury/juror-01.md`) are stable plumbing and are deliberately never renamed, so existing runs keep working. Only the displayed vocabulary changes.

## Calibration audit

The math is tested at two levels:

- **`tests/test_calibration.py`** - known-answer and invariance tests: analytic Jacobi eigenvalues, Kish bounds, collapse under identical reasoning, BTS neutrality, Bayesian monotonicity/asymmetry/frame penalties, and ballot parsing.
- **`benchmarks/calibrate.py`** - a deterministic synthetic benchmark with known ground truth across four panel regimes (independent, correlated, sycophantic, groupthink), scoring raw vote share vs. naive Bayes vs. the decorrelated posterior (Brier, log loss, ECE). CI runs its invariant check.

The benchmark is deliberately honest about the trade-off: decorrelation helps most when reviewers err together, and is conservative when they are genuinely independent. It audits the arithmetic; it does not claim to model human jurors.

## Extending

- **New juror lens:** add an object to `epistemic_archetypes` in `jurors.json` (`id`, `name`, `epistemic_family`, `method`, `lens`, `falsification_focus`, `mandatory_checks`).
- **New domain taxonomy:** extend `knowledge_taxonomy` in `jurors.json`.
- **New phase or brief:** update `PHASES`, `jobs()`, and the template in `brief_text()` together, plus the phase lists in `SKILL.md`.
- **Docker/CI use:** the engine runs headless; only the sub-agent execution needs an agent.
