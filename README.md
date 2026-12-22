# COURT - Epistemology-First AI Tribunal & Anti-Sycophancy LLM Council

**Put real cases, ideas, papers, and high-stakes decisions on trial - with zero API keys, zero dependencies, and mathematical anti-sycophancy.**

*Real inputs in. Researched adversarial jury out. Every claim on the docket.*

![License: MIT](https://img.shields.io/badge/license-MIT-000000.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-000000.svg)
![Dependencies: stdlib only](https://img.shields.io/badge/deps-stdlib%20only-000000.svg)
![API Keys: none](https://img.shields.io/badge/api%20keys-none-000000.svg)
![Agent Skill](https://img.shields.io/badge/agent%20skill-SKILL.md-000000.svg)
![Works with Claude Code, Codex, OpenCode, Cursor, Gemini CLI, Copilot](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex%20%7C%20OpenCode%20%7C%20Cursor%20%7C%20Gemini%20CLI%20%7C%20Copilot-000000.svg)

[Quick Start](#quick-start) | [Comparison](#how-court-compares-to-llm-councils-and-court-skill) | [Sample Verdict](#sample-output-open-research-synthesis) | [Math](#the-mathematics) | [CLI](#cli) | [FAQ](#frequently-asked-questions) | [Docs](https://muslim1446.github.io/court-tribunal/)

---

COURT is a free, MIT-licensed [Agent Skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) (`SKILL.md`) that turns your existing AI coding agent into a five-phase adversarial tribunal: **discovery, opening, rebuttal, a dynamically synthesized multidisciplinary jury, and a presiding arbiter**. What comes back is a calibrated verdict, the complete plain-file written record, and a self-contained offline HTML court docket.

Works anywhere an agent reads `SKILL.md` or `AGENTS.md`: **Claude Code, Codex, OpenCode, Cursor, Gemini CLI, GitHub Copilot**, and compatible tools. If you are looking for an **AI court simulator**, **LLM jury**, **LLM council alternative**, **multi-agent debate engine**, or **anti-sycophancy skill**, COURT runs the full pipeline locally using only the Python standard library - no extra subscriptions, no API keys, and no network calls from the engine by default.

No fictional cases. No vibes-based verdicts. No jury that agrees just because the room does.

## How COURT compares to LLM councils and `court-skill`

| Capability | Single LLM Chat | Persona-Only Jury (`court-skill`) | API-Key Multi-Model Councils | **COURT v2.0** |
|---|---|---|---|---|
| API key / extra billing required | No | No | Yes (OpenRouter / multi-provider) | **No (runs inside your active agent)** |
| Supported agents | One chat UI | Primarily Claude Code | CLI / MCP / Web app | **Claude Code, Codex, OpenCode, Cursor, Gemini CLI, Copilot, `AGENTS.md`** |
| Jury composition | 1 model | Fixed 12 personas | 3-5 fixed models | **Dynamic orthogonal jury synthesized per case from epistemic archetypes** |
| Live-researched methodology | No | No | No | **Yes (`blueprint.json` with `[UNVERIFIED-NO-WEB]` gap tags)** |
| Correlated-error decorrelation | No | No | No | **Yes (Kish `N_eff`, eigen-effective rank, CorrFilter `alpha(S)`)** |
| Agreeableness / crowd-sycophancy math | No | No | Majority / Borda vote | **Yes (Jain asymmetric TPR/TNR log-odds + Prelec BTS + veto/JMOL)** |
| Open scientific research synthesis | Ad-hoc | Binary guilty/not guilty | Debate summary | **Yes (`CONDITIONAL_SYNTHESIS` + construct-match audit)** |
| Unrepresented / informal user mode | No | No | No | **Yes (Simulated Registrar + Bilateral Counsel + preservation checklist)** |
| Dependencies & offline audit trail | Cloud only | Markdown + Python | API SDKs / server | **Python 3.10+ stdlib only + plain `.md`/`.json` + offline `docket.html`** |

A live-verified landscape of 60+ rivals - stars, licenses, activity - with an honest scoreboard of where COURT leads and where it trails: [`docs/COMPETITIVE-LANDSCAPE.md`](docs/COMPETITIVE-LANDSCAPE.md).

## Why another AI "judge"?

Ask one model whether an idea or claim is sound and you will usually get agreement in a confident tone. Wrap the same model in twelve personas and it helps less than it looks: the jurors share the same training priors, so their mistakes are correlated, and a correlated jury is one juror with twelve votes.

COURT attacks that on four fronts:

1. **Correlated juries.** Votes are decorrelated before they are counted: Kish effective sample size, eigen-effective rank, and a correlation-filter support ratio determine how much independent evidence a panel actually provides.
2. **Agreeableness asymmetry.** Models say yes far more readily than they say no. An asymmetric sensitivity/specificity model (Jain TPR/TNR log-odds correction) penalizes that asymmetry instead of trusting raw headcount.
3. **Omitted variables.** Transformer narratives read coherently by leaving things out. Dedicated omission, boundary-condition, conservation, incentive, and formal-consistency archetypes hunt specifically for what the record does *not* say.
4. **First-person advocacy.** The whole conversation is neutralized into a third-person case record before trial, so the tribunal never inherits the proponent's framing, urgency, or flattering adjectives.

Then the legal layer does what courts do: the proponent carries the burden of production and persuasion, a calibrated standard of proof applies, questions of Fact, Method, and Law stay separated, admissibility is gatekept, and unsupported consensus can be overturned as a matter of law (JMOL).

## Sample output (open-research synthesis)

<details>
<summary><strong>Click to inspect a real redacted run: <code>CONDITIONAL_SYNTHESIS</code> (12-reviewer scientific review)</strong></summary>

<br>

**Question:** Whether psychological, neuroscientific, and HCI evidence supports the claim that others do not meaningfully attend to or care about a person's social-media activity or absence.

**Mode:** `universal` / `open_research` | **Standard:** `exploratory` | **Blueprint web-verified:** `True`

| Metric | Value | Epistemic Meaning |
|---|---|---|
| Calibrated Posterior Warrant | **50.0%** (req >= 50.0%) | Prior 50% adjusted for asymmetric TPR/TNR & dependence |
| Effective Independent Votes (`N_eff`) | **2.53** Kish / **5.19** Eigen (of 12) | Ceiling `1 / rho_bar ~= 2.9`; mean overlap `rho_bar = 0.341` |
| CorrFilter Support Ratio `alpha(S)` | W: 0.00 / C: 1.59 / U: 0.00 / I: 0.00 | Redundancy-discounted faction strength |
| Prelec BTS Crowd Sycophancy Check | Pred AI Agree: 39% vs Actual W: 0% | `I_war = -2.298`, `I_rej = +0.444` |
| Gatekeeper / Veto Audit | Fatal Defects: 0 (Veto=False) | Frame Flips: 0 | JMOL Override: False |

**Bottom-line synthesis:** Instead of flattening nuance into a generic "yes" or "no," all 12 independent reviewers returned `CONDITIONAL`:
- **S1 Attention (`CONDITIONAL`):** Broadcast exposure is broad and underestimated (Bernstein et al., CHI 2013, 222k users: ~61% monthly reach vs 27% user guesses), though reach is not attention or caring.
- **S2 Valuation (`CONDITIONAL` / `OPEN`):** Close-friend likes track maintenance while acquaintance likes track reciprocity (Stsiampkouskaya et al., 2023); inner-circle valuation of absence remains unmeasured.
- **S3 Consequence (`OPEN`):** Active exclusion studies (Tobin et al., 2015; Eisenberger et al., 2003) measure the *excluded* person's distress, not third-party caring after voluntary departure.
- **S4 Measurement sensitivity (`REFUTED`):** Passive sensing (median N=52) and neuroscience power (8-31%, Button et al., 2013) plus replication shrinkage (OSC 2015) limit inferring internal caring from logs.

Full plain-file record generated locally inside `.court/<run-id>/` alongside a read-only offline `docket.html`.
</details>

## The five phases

| # | Phase | Who | What it produces |
|---|-------|-----|------------------|
| 1 | **Discovery** | Gatekeeper | Live web research, then `blueprint.json` (governing standards, role map, quantitative and qualitative methodology, failure modes) and `panel.json` (an orthogonal jury aligned to the blueprint) |
| 2 | **Opening** | Prosecution & defense | The strongest honest case on each side, under the governing standard |
| 3 | **Rebuttal** | Prosecution & defense | Each side answers the other's points |
| 4 | **Jury** | N independent jurors | Nine structured fields per juror: verdict, confidence, predicted crowd endorsement, frame shift, fatal defect, omissions, reason, deciding fact, falsification criterion |
| 5 | **Judge** | Presiding arbiter | A ruling that separates Fact, Method, and Law, plus the Conditions for Warrant |

The jury is not a static cast of characters. Each archetype (Popperian falsificationist, Bayesian calibrationist, causal-mechanistic analyst, omission auditor, conservation analyst, formal logician, incentive theorist, standpoint epistemologist, and more) is bound to a real-world specialty synthesized for the matter at hand.

## What lands on disk

Everything is written inside `.court/` in the working directory; nothing else is touched.

```text
.court/<run-id>/
  case.md                 # neutralized, third-person case record
  state.json              # trial state (jury, standard, posture, phase)
  blueprint.json          # web-researched domain methodology
  panel.json              # synthesized jury for this matter
  discovery/gatekeeper.md
  opening/{prosecution,defense}.md
  rebuttal/{prosecution,defense}.md
  jury/juror-01.md ...    # one independent opinion per juror
  judge/judge.md
  tally.json              # the calibration numbers
  VERDICT.md              # rendered ruling
  docket.html             # offline, read-only docket mirror
```

The plain files are the source of truth. `docket.html` is a sidecar view, regenerated from them by `.court/docket_gen.py`.

## Quick start

The skill is a complete folder: `SKILL.md` plus `court.py` and `jurors.json`. Install the whole folder, never just the markdown.

```bash
git clone https://github.com/muslim1446/court-tribunal.git
cd court-tribunal

# Install globally for OpenCode, Claude Code, and Codex at once
python install.py --tool all --scope global
```

| Tool | Loads from | Invoke | Setup |
|------|-----------|--------|-------|
| **OpenCode** | `.opencode/skills/`, plus `.claude/skills/` and `.agents/skills/` | `/court` | Wired in this repo. Global: `python install.py --tool opencode --scope global` |
| **Claude Code** | `.claude/skills/` | `/court` | `python install.py --tool claude --scope global` (or `--scope project`) |
| **Codex** | `.agents/skills/`, `AGENTS.md` | `$court` | `python install.py --tool codex --scope global` |
| **Cursor** | `AGENTS.md`, `.cursor/rules/` | Ask for it | Open the repo; `.cursor/rules/court.mdc` points at the skill |
| **Gemini CLI** | `GEMINI.md` (and `AGENTS.md` if configured) | Ask for it | `GEMINI.md` is provided; add `AGENTS.md` to `context.fileName` for full rules |
| **GitHub Copilot** | `.github/copilot-instructions.md`, `AGENTS.md` | Ask for it | Open the repo in agent mode |
| **Anything else** | Whatever reads `SKILL.md` | Paste or point | Copy `.opencode/skills/court/` wherever the tool looks for skills |

Full installation and troubleshooting notes: [`docs/INSTALL.md`](docs/INSTALL.md).

## The mathematics

The tally is not a headcount. `tally.json` exposes every number, and `VERDICT.md` renders them as an anti-sycophancy table.

| Mechanism | What it corrects |
|-----------|------------------|
| **Kish effective sample size** | Correlated jurors: `N_eff = N / (1 + (N - 1) * rho_bar)` |
| **Eigen-effective rank** | One dominant opinion masquerading as many |
| **CorrFilter support ratio `alpha(S)`** | Redundancy-discounted strength of each faction |
| **Jain asymmetric TPR/TNR log-odds** | Models that say "yes" far more reliably than "no" |
| **Prelec Bayesian Truth Serum** | Crowd sycophancy: predicted vs. actual agreement |
| **Frame-drift and fatal-defect audit** | Jurors who moved the goalposts, or found one decisive flaw |
| **Minority veto and JMOL** | A well-founded minority that blocks consensus; unsupported majority overturned as a matter of law |

### Does the math actually help?

The claims above are audited, not just asserted:

- `tests/test_calibration.py` - known-answer and invariance tests: Jacobi eigenvalues against analytic values, Kish bounds (`1 <= N_eff <= N`), collapse to one under identical reasoning, BTS neutrality when a balanced panel matches its prediction, monotonicity and asymmetry of the Bayesian update, frame-flip penalties, and ballot parsing/clamping.
- `benchmarks/calibrate.py` - a reproducible synthetic benchmark with known ground truth. It simulates reviewer panels under four regimes and scores raw vote share, a naive independent Bayesian update, and COURT's decorrelated posterior by Brier score, log loss, and expected calibration error.

One run (`--trials 400 --seed 7`, 12 reviewers):

| Regime | mean N_eff | raw Brier | naive Brier | COURT Brier |
|--------|-----------:|----------:|------------:|------------:|
| independent | 4.35 | **0.092** | 0.112 | 0.108 |
| correlated errors | 2.63 | 0.505 | 0.596 | **0.344** |
| sycophantic | 3.36 | 0.264 | 0.274 | **0.147** |
| groupthink | 1.72 | 0.741 | 0.888 | **0.500** |

Read honestly: decorrelation cuts Brier error by roughly a third when reviewers err together - the failure mode it exists for - and is slightly conservative when reviewers are genuinely independent, where raw voting wins. Synthetic panels with a known truth are not human jurors: they test the arithmetic, not the psychology.

Run it yourself: `python benchmarks/calibrate.py`.

**Cross-vendor panels and historical calibration.** `init --models claude,gpt,gemini` spreads the panel's seats round-robin across model families and records each assignment (`court.py roster`). Because a verdict can later be checked against reality, `court.py outcome --run <id> --truth true|false` records what actually happened and `court.py calibration` reports Brier score and accuracy over time - the path from a synthetic benchmark to a real labeled calibration set. `court.py gate` turns the tally into a CI-friendly exit code for merges and decisions.

## Standards of proof

Pick `--standard` to match the stakes, or let the engine choose.

| Standard | Prior | Threshold | Use for |
|----------|-------|-----------|---------|
| `exploratory` | 0.50 | 0.50 | Preliminary screening; open research synthesis |
| `preponderance` | 0.40 | 0.55 | General adjudication; civil, factual, operational matters |
| `clear-convincing` | 0.30 | 0.75 | Empirical and scientific claims; high-stakes strategy |
| `beyond-doubt` | 0.20 | 0.90 | Safety-critical, clinical, regulatory, irreversible decisions |

## Modes

| Flag | Values | Meaning |
|------|--------|---------|
| `--mode` | `auto`, `legal`, `universal` | Real legal dispute vs. any other real-world discipline |
| `--inquiry` | `auto`, `adjudication`, `open_research` | Adjudicate a claim, or synthesize an open research question |
| `--posture` | `auto`, `formal`, `informal` | Compiled dossier vs. an ordinary, unrepresented user's account |
| `--jury N` | 3-12 | Panel size (12 by default); `--quick` uses 6 |

In `informal` posture the tribunal also activates a **Simulated Court Registrar** (forum routing, limitation audit, evidence-preservation roadmap) and **Simulated Bilateral Counsel**, without ever fabricating missing facts.

In `universal` mode the briefs, the rendered verdict, and the docket speak the researched field's language - reviewers, a synthesis chair, a review record - instead of the court's; `legal` mode keeps the full tribunal framing. Domain rules are never hardcoded: Discovery must research them, and hardcoded constants or memorized rule tables are audited as defects where the field expects a general mechanism.

In `universal` + `open_research` mode the system bears the research burden: it builds sub-claims and a cross-discipline evidence bridge, audits construct match (`measures_what`, `who_is_measured`, moderator scope), strips all courtroom language, and returns `CONDITIONAL_SYNTHESIS` rather than flattening nuance.

## CLI

```bash
# Preview the trial size for a 12-juror preponderance panel
python .opencode/skills/court/court.py plan --jury 12 --standard preponderance

# Open a trial from a neutralized case record
python .opencode/skills/court/court.py init --case-file .court/case.md --mode auto --posture auto

# Work the phases
python .opencode/skills/court/court.py next
python .opencode/skills/court/court.py prompts discovery   # discovery | opening | rebuttal | jury | judge
python .opencode/skills/court/court.py check jury

# Calibrate, then render the verdict
python .opencode/skills/court/court.py tally
python .opencode/skills/court/court.py render

# Refresh the offline docket for a run
python .court/docket_gen.py .court/<run-id>

# Audit blueprint provenance (offline; --fetch also checks each source URL live)
python .opencode/skills/court/court.py verify-sources
python .opencode/skills/court/court.py verify-sources --file .court/<run-id>/blueprint.json --fetch

# Spread panel seats across model families, then inspect the assignment
python .opencode/skills/court/court.py init --case-file .court/case.md --models claude,gpt,gemini
python .opencode/skills/court/court.py roster

# Record what actually happened, then measure calibration over time
python .opencode/skills/court/court.py outcome --run <run-id> --truth true
python .opencode/skills/court/court.py calibration

# Block a merge or decision when a run fails (exit code 2)
python .opencode/skills/court/court.py gate --fail-on UNWARRANTED --min-posterior 0.55
```

`init` also accepts `--panel-file`, `--domain`, `--seed`, `--tpr`, `--tnr`, and `--rho-floor`. See [`docs/FLAGS.md`](docs/FLAGS.md) for every flag and phase, and [`docs/CASE-FORMAT.md`](docs/CASE-FORMAT.md) for the case record schema.

## Domains

The same engine, unchanged, spans the full space of real-world questions:

- **Law:** civil, criminal, employment, contract, tort, consumer, family, regulatory, pre-filing viability
- **Science and medicine:** empirical claims, literature synthesis, study design, clinical questions
- **Mathematics and logic:** proofs, counterexamples, formalization
- **Linguistics and history:** textual claims, translation disputes, historical attribution
- **Engineering and economics:** architecture decisions, feasibility, cost models, mechanism design
- **Open research:** multi-study synthesis where no exact-keyword paper exists

Discovery is required to research the governing standards live instead of guessing them from training weights. Unreachable items stay visibly tagged `[UNVERIFIED-NO-WEB]`.

## Frequently asked questions

### What is the difference between COURT and `court-skill`?
COURT descends from the MIT-licensed [`court-skill`](https://github.com/alexyc9381/court-skill) by Alex Chen and keeps the core adversarial trial idea, then upgrades it into a universal multi-domain tribunal with live web-researched `blueprint.json` standards, dynamically synthesized epistemic juror panels, Kish/eigen/CorrFilter decorrelation, Jain asymmetric TPR/TNR calibration, Prelec Bayesian Truth Serum scoring, open-research `CONDITIONAL_SYNTHESIS`, unrepresented `informal` posture, an offline HTML docket, and multi-tool packaging beyond Claude Code.

### Is COURT a free LLM council alternative with no API key?
Yes. Unlike hosted or OpenRouter-based LLM councils that require extra API keys and per-call billing, COURT runs inside whichever coding agent you already use (Claude Code, Codex, OpenCode, Cursor, Gemini CLI, GitHub Copilot) using only the Python 3.10+ standard library.

### How does COURT prevent LLM and Claude Code sycophancy?
It targets four root causes at once: neutralizing first-person framing into a third-person record, isolating jurors so they cannot anchor on one another, correcting correlated errors via Kish `N_eff` / eigen-effective rank / CorrFilter, and applying Jain asymmetric TPR/TNR log-odds plus Prelec Bayesian Truth Serum and fatal-defect vetoes/JMOL so agreeableness bias cannot pass unsupported consensus.

### Can COURT evaluate non-legal scientific, engineering, or business claims?
Yes. Pass `--mode universal` (or leave `--mode auto`). For open research questions without a pre-compiled dossier, `--inquiry open_research` shifts the research burden onto Discovery, strips all courtroom jargon, audits construct validity, and emits `CONDITIONAL_SYNTHESIS` instead of forcing a false binary verdict.

### Does the Python engine send my case data to external servers?
No, by default. `court.py`, `docket_gen.py`, and `install.py` are stdlib-only and make zero network calls unless you explicitly pass `--fetch` to `court.py verify-sources`, which only requests the source URLs already listed in your `blueprint.json`. Trial records stay local in git-ignored `.court/<run-id>/`. Only your host agent performs web research during Discovery if your tool has web access enabled. See [`SECURITY.md`](SECURITY.md).

### Is COURT legal advice?
No. It is a theoretical educational simulator. Treat verdicts as structured, adversarial second opinions - never as binding legal, medical, or financial advice.

## Repository map

```text
.
  AGENTS.md                    # universal agent rules (OpenCode, Codex, Cursor, Copilot)
  CLAUDE.md                    # Claude Code entrypoint
  GEMINI.md                    # Gemini CLI entrypoint
  .opencode/
    commands/
      court.md                 # /court standing directives
      LOBBY.MD                 # simulation scope, ethics, docket formatting
    skills/court/
      SKILL.md                 # the skill protocol (canonical)
      court.py                 # trial engine: state, prompts, calibration, render
      jurors.json              # epistemic archetypes and taxonomy
  .claude/skills/court/        # Claude Code entrypoint (thin)
  .agents/skills/court/        # Codex entrypoint (thin)
  .cursor/rules/court.mdc      # Cursor rule (thin)
  .github/copilot-instructions.md
  .court/docket_gen.py         # offline HTML docket renderer
  docs/                        # install, flags, case format, architecture, site
  benchmarks/calibrate.py      # synthetic calibration audit of the math
  tests/                       # stdlib unittest smoke + calibration suites
  install.py                   # multi-tool installer
```

## Lineage and credits

COURT descends from the MIT-licensed [court-skill](https://github.com/alexyc9381/court-skill) by **Alex Chen** ([@nocodealex](https://chen.media)), and extends it into a universal, multi-domain tribunal engine with web-researched blueprints, dynamic jury synthesis, asymmetric Bayesian calibration, and an offline docket. The original copyright notice is preserved in [`LICENSE`](LICENSE). All later contributions are credited to the COURT authors.

## Contributing & documentation

- [Documentation site](https://muslim1446.github.io/court-tribunal/) | [Install guide](docs/INSTALL.md) | [CLI flags](docs/FLAGS.md) | [Case format](docs/CASE-FORMAT.md) | [Architecture](docs/ARCHITECTURE.md) | [Changelog](CHANGELOG.md) | [Security](SECURITY.md)
- Issues and PRs are welcome (Python stdlib only; plain files remain the source of truth). Read [`CONTRIBUTING.md`](CONTRIBUTING.md) first.

## License

[MIT](LICENSE) - free to use, modify, and distribute with attribution.

## Disclaimer

COURT is a theoretical educational simulator. It is not a lawyer, a judge, a doctor, or a financial adviser, and its output is not legal or professional advice. The jury is made of language models: treat a verdict as a structured, adversarial second opinion, not as a binding decision. All proceedings, verdicts, and penalties are simulated for study; nothing here is a real court order, and nothing is enforced. Cases evaluated must be real and non-fictional; the analysis around them is theoretical.
