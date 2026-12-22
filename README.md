# COURT

**An epistemology-first, anti-sycophancy AI tribunal.**

*Real cases in. Adversarial jury out. Every claim on the docket.*

![License: MIT](https://img.shields.io/badge/license-MIT-000000.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-000000.svg)
![Agent Skill](https://img.shields.io/badge/agent%20skill-SKILL.md-000000.svg)
![Works with OpenCode, Claude Code, Codex, Cursor, Gemini CLI](https://img.shields.io/badge/works%20with-OpenCode%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Gemini%20CLI-000000.svg)

---

COURT is an [Agent Skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) that turns a capable AI agent into a full tribunal. Give it a real case, a scientific question, a paper, a dataset, a business proposition, or a legal dispute, and it runs a five-phase adversarial trial: **discovery, opening, rebuttal, a multidisciplinary jury synthesized for the matter, and a presiding arbiter**. What comes back is a calibrated verdict, the complete written record, and a self-contained HTML docket you can read offline.

It works anywhere an agent can read a `SKILL.md` or an `AGENTS.md`: OpenCode, Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, and compatible tools. You may know this pattern as an AI court simulator, an LLM jury, a multi-agent tribunal, or adversarial deliberation. COURT is the full pipeline.

No fictional cases. No vibes-based verdicts. No jury that agrees just because the room does.

## Why another AI "judge"?

Ask one model whether an idea is sound and you will usually get agreement in a confident tone. Wrap the same model in twelve personas and it helps less than it looks: the jurors share the same training priors, so their mistakes are correlated, and a correlated jury is one juror with twelve votes.

COURT attacks that on four fronts:

1. **Correlated juries.** Votes are decorrelated before they are counted: Kish effective sample size, eigen-effective rank, and a correlation-filter support ratio determine how much independent evidence a panel actually provides.
2. **Agreeableness asymmetry.** Models say yes far more readily than they say no. An asymmetric sensitivity/specificity model (Jain TPR/TNR log-odds correction) penalizes that asymmetry instead of trusting the raw headcount.
3. **Omitted variables.** Transformer narratives read coherently by leaving things out. Dedicated omission, boundary-condition, conservation, incentive, and formal-consistency archetypes hunt specifically for what the record does *not* say.
4. **First-person advocacy.** The whole conversation is neutralized into a third-person case record before trial, so the tribunal never inherits the proponent's framing, urgency, or flattering adjectives.

Then the legal layer does what courts do: the proponent carries the burden of production and persuasion, a calibrated standard of proof applies, questions of Fact, Method, and Law stay separated, admissibility is gatekept, and unsupported consensus can be overturned as a matter of law (JMOL).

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

```
.court/<run-id>/
├── case.md                 # neutralized, third-person case record
├── state.json              # trial state (jury, standard, posture, phase)
├── blueprint.json          # web-researched domain methodology
├── panel.json              # synthesized jury for this matter
├── discovery/gatekeeper.md
├── opening/{prosecution,defense}.md
├── rebuttal/{prosecution,defense}.md
├── jury/juror-01.md …      # one independent opinion per juror
├── judge/judge.md
├── tally.json              # the calibration numbers
├── VERDICT.md              # rendered ruling
└── docket.html             # offline, read-only docket mirror
```

The plain files are the source of truth. `docket.html` is a sidecar view, regenerated from them by `.court/docket_gen.py`.

## Quick start

The skill is a complete folder: `SKILL.md` plus `court.py` and `jurors.json`. Install the whole folder, never just the markdown.

| Tool | Loads from | Invoke | Setup |
|------|-----------|--------|-------|
| **OpenCode** | `.opencode/skills/`, plus `.claude/skills/` and `.agents/skills/` | `/court` | Already wired in this repo. Global: `python install.py --tool opencode --scope global` |
| **Claude Code** | `.claude/skills/` | `/court` | `python install.py --tool claude --scope global` (or project scope) |
| **Codex** | `.agents/skills/`, `AGENTS.md` | `$court` | `python install.py --tool codex --scope global` |
| **Cursor** | `AGENTS.md`, `.cursor/rules/` | Ask for it | Open the repo; the rule in `.cursor/rules/court.mdc` points at the skill |
| **Gemini CLI** | `GEMINI.md` (and `AGENTS.md` if configured) | Ask for it | `GEMINI.md` is provided; add `AGENTS.md` to `context.fileName` if you want the full rules |
| **GitHub Copilot** | `.github/copilot-instructions.md`, `AGENTS.md` | Ask for it | Open the repo in agent mode |
| **Anything else** | Whatever reads `SKILL.md` | Paste or point | Copy `.opencode/skills/court/` wherever the tool looks for skills |

Claude Code, Codex, and OpenCode all use the same open **Agent Skills** format (`SKILL.md`). OpenCode additionally reads the other tools' skill folders for compatibility, so one installation often serves several tools.

## The mathematics

The tally is not a headcount. `tally.json` exposes every number, and `VERDICT.md` renders them as an anti-sycophancy table.

| Mechanism | What it corrects |
|-----------|------------------|
| **Kish effective sample size** | Correlated jurors: `N_eff = N / (1 + (N − 1) · ρ̄)` |
| **Eigen-effective rank** | One dominant opinion masquerading as many |
| **CorrFilter support ratio α(S)** | Redundancy-discounted strength of each faction |
| **Jain asymmetric TPR/TNR log-odds** | Models that say "yes" far more reliably than "no" |
| **Prelec Bayesian Truth Serum** | Crowd sycophancy: predicted vs. actual agreement |
| **Frame-drift and fatal-defect audit** | Jurors who moved the goalposts, or found one decisive flaw |
| **Minority veto and JMOL** | A well-founded minority that blocks consensus; unsupported majority overturned as a matter of law |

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
| `--jury N` | 3–12 | Panel size (12 by default); `--quick` uses 6 |

In `informal` posture the tribunal also activates a **Simulated Court Registrar** (forum routing, limitation audit, evidence-preservation roadmap) and **Simulated Bilateral Counsel**, without ever fabricating missing facts.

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
```

`init` also accepts `--panel-file`, `--domain`, `--seed`, `--tpr`, `--tnr`, and `--rho-floor`. See [`docs/FLAGS.md`](docs/FLAGS.md) for every flag and phase.

## Domains

The same engine, unchanged, spans the full space of real-world questions:

- **Law:** civil, criminal, employment, contract, tort, consumer, family, regulatory, pre-filing viability
- **Science and medicine:** empirical claims, literature synthesis, study design, clinical questions
- **Mathematics and logic:** proofs, counterexamples, formalization
- **Linguistics and history:** textual claims, translation disputes, historical attribution
- **Engineering and economics:** architecture decisions, feasibility, cost models, mechanism design
- **Open research:** multi-study synthesis where no exact-keyword paper exists

Discovery is required to research the governing standards live instead of guessing them from training weights. Unreachable items stay visibly tagged `[UNVERIFIED-NO-WEB]`.

## Repository map

```
.
├── AGENTS.md                    # universal agent rules (OpenCode, Codex, Cursor, Copilot)
├── CLAUDE.md                    # Claude Code entrypoint
├── GEMINI.md                    # Gemini CLI entrypoint
├── .opencode/
│   ├── commands/
│   │   ├── court.md             # /court standing directives
│   │   └── LOBBY.MD             # simulation scope, ethics, docket formatting
│   └── skills/court/
│       ├── SKILL.md             # the skill protocol (canonical)
│       ├── court.py             # trial engine: state, prompts, calibration, render
│       └── jurors.json          # epistemic archetypes and taxonomy
├── .claude/skills/court/         # Claude Code entrypoint (thin)
├── .agents/skills/court/         # Codex entrypoint (thin)
├── .cursor/rules/court.mdc       # Cursor rule (thin)
├── .github/copilot-instructions.md
├── .court/docket_gen.py         # offline HTML docket renderer
├── docs/                        # install, flags, architecture, publishing
├── tests/                       # stdlib unittest smoke suite
└── install.py                   # multi-tool installer
```

## Lineage and credits

COURT descends from the MIT-licensed [court-skill](https://github.com/alexyc9381/court-skill) by **Alex Chen** ([@nocodealex](https://chen.media)), and extends it into a universal, multi-domain tribunal engine with web-researched blueprints, dynamic jury synthesis, asymmetric Bayesian calibration, and an offline docket. The original copyright notice is preserved in [`LICENSE`](LICENSE). All later contributions are credited to the COURT authors.

## Contributing

Issues and pull requests are welcome. The engine is deliberately dependency-free (Python standard library only), and the plain files are the source of truth. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a PR.

## License

[MIT](LICENSE) - free to use, modify, and distribute with attribution.

## Disclaimer

COURT is a theoretical educational simulator. It is not a lawyer, a judge, a doctor, or a financial adviser, and its output is not legal or professional advice. The jury is made of language models: treat a verdict as a structured, adversarial second opinion, not as a binding decision. All proceedings, verdicts, and penalties are simulated for study; nothing here is a real court order, and nothing is enforced. Cases evaluated must be real and non-fictional; the analysis around them is theoretical.
