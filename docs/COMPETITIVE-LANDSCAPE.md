# Competitive landscape

**Verified 2026-12-22.** This document is the research-and-synthesis record behind COURT's positioning. It separates what was verified live from what was claimed in a pasted audit, and it is deliberately honest about where COURT leads and where it does not.

## 1. Method

- **61 named GitHub repositories** were queried live through the GitHub GraphQL API (stars, license, topics, last push, archived status). **60 resolved**; `jtsilverman/council` does not exist under that name and is recorded as unverified.
- **The non-repository rivals** were researched on the open web: `llmcouncil.ai`, `council-ai.app`, `Suprmind`, and the two aggregation papers (RoPoLL, Bayesian Truth Serum for LLMs).
- **COURT's own method citations were checked**, because an unverifiable citation is a vulnerability:
  - *Beyond Consensus: Mitigating the Agreeableness Bias in LLM Judge Evaluations* - Jain et al., arXiv:2510.11822 (verified).
  - *Agreement Overstates Evidence: Error Dependence in LLM Judge Consensus* - the CorrFilter paper, arXiv:2609.22512 (verified).
  - *RoPoLL: Robust Panel of LLM Judges* - Acharya et al., arXiv:2606.30931 (verified).

Star counts are a popularity signal, not a quality signal, and they are a snapshot. The full verified field follows; the repository named in each row is the unit of comparison.

## 2. The verified field

### Direct courtroom, jury and anti-sycophancy skills (18)

| Repository | Stars | License | Last push |
|---|---:|---|---|
| [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) | 7303 | NOASSERTION | 2026-12-22 |
| [aiwithremy/claude-skills-llm-council](https://github.com/aiwithremy/claude-skills-llm-council) | 3705 | none | 2026-04-26 |
| [tenfoldmarc/llm-council-skill](https://github.com/tenfoldmarc/llm-council-skill) | 1132 | none | 2026-04-18 |
| [alexyc9381/court-skill](https://github.com/alexyc9381/court-skill) | 526 | MIT | 2026-10-04 |
| [OneWave-AI/claude-skills](https://github.com/OneWave-AI/claude-skills) | 486 | MIT | 2026-12-04 |
| [Ibrahim-3d/orchestrator-supaconductor](https://github.com/Ibrahim-3d/orchestrator-supaconductor) | 382 | AGPL-3.0 | 2026-09-27 |
| [asgard-ai-platform/skills](https://github.com/asgard-ai-platform/skills) | 253 | MIT | 2026-06-06 |
| [ngmeyer/council-review](https://github.com/ngmeyer/council-review) | 18 | MIT | 2026-05-31 |
| [ilyautov/consilium-principis](https://github.com/ilyautov/consilium-principis) | 10 | MIT | 2026-11-26 |
| [markusbegerow/board-of-directors](https://github.com/markusbegerow/board-of-directors) | 8 | MIT | 2026-12-20 |
| [ngmeyer/skills](https://github.com/ngmeyer/skills) | 5 | MIT | 2026-12-13 |
| [malinskibeniamin/skills](https://github.com/malinskibeniamin/skills) | 4 | MIT | 2026-12-22 |
| [vinimrdi/critical-evaluation](https://github.com/vinimrdi/critical-evaluation) | 1 | NOASSERTION | 2026-11-10 |
| [Azhu9701/Mock-Court](https://github.com/Azhu9701/Mock-Court) | 1 | NOASSERTION | 2026-07-14 |
| [paveldevyatov/karpathy-llm-council-skill](https://github.com/paveldevyatov/karpathy-llm-council-skill) | 0 | MIT | 2026-08-02 |
| [jremick/method-council](https://github.com/jremick/method-council) | 0 | Apache-2.0 | 2026-12-20 |
| [Rockiez/dialectica](https://github.com/Rockiez/dialectica) | 0 | none | 2026-12-01 |
| [davidbrown1775/quorum-skill](https://github.com/davidbrown1775/quorum-skill) | 0 | MIT | 2026-07-09 |

### Multi-model council apps and CLIs (8)

| Repository | Stars | License | Last push |
|---|---:|---|---|
| [karpathy/llm-council](https://github.com/karpathy/llm-council) | 27850 | none | 2025-11-22 |
| [jacob-bd/llm-council-plus](https://github.com/jacob-bd/llm-council-plus) | 358 | MIT | 2026-06-08 |
| [theerud/gemini-llm-council](https://github.com/theerud/gemini-llm-council) | 17 | MIT | 2026-04-29 |
| [elicortez/llm-council-copilot-sdk](https://github.com/elicortez/llm-council-copilot-sdk) | 3 | none | 2026-01-22 |
| [TheAIHorizon/Consilium](https://github.com/TheAIHorizon/Consilium) | 2 | NOASSERTION | 2026-09-06 |
| [danielrosehill/LLM-Council-Grounded](https://github.com/danielrosehill/LLM-Council-Grounded) | 1 | none | 2026-04-23 |
| [meisamsharahi/aiCouncil](https://github.com/meisamsharahi/aiCouncil) | 0 | MIT | 2026-04-15 |
| jtsilverman/council | - | - | - |

### Cross-vendor debate and technical-review plugins (20)

| Repository | Stars | License | Last push |
|---|---:|---|---|
| [0xNyk/council-of-high-intelligence](https://github.com/0xNyk/council-of-high-intelligence) | 5087 | MIT | 2026-12-21 |
| [dair-ai/dair-academy-plugins](https://github.com/dair-ai/dair-academy-plugins) | 624 | MIT | 2026-07-21 |
| [sherifkozman/the-llm-council](https://github.com/sherifkozman/the-llm-council) | 99 | MIT | 2026-12-14 |
| [wan-huiyan/agent-review-panel](https://github.com/wan-huiyan/agent-review-panel) | 39 | MIT | 2026-12-13 |
| [jonathansantilli/freemad](https://github.com/jonathansantilli/freemad) | 22 | MIT | 2026-09-04 |
| [zhjai/agent-arena](https://github.com/zhjai/agent-arena) | 22 | MIT | 2026-10-09 |
| [yeameen/claude-code-review-council](https://github.com/yeameen/claude-code-review-council) | 21 | MIT | 2026-09-09 |
| [am-will/llm-council](https://github.com/am-will/llm-council) | 18 | none | 2026-01-22 |
| [deployhq/review-council](https://github.com/deployhq/review-council) | 11 | MIT | 2026-12-18 |
| [SameerKhan/model-crosscheck](https://github.com/SameerKhan/model-crosscheck) | 11 | MIT | 2026-12-09 |
| [rube-de/cc-skills](https://github.com/rube-de/cc-skills) | 11 | MIT | 2026-12-02 |
| [berkayturanci/ai-jury](https://github.com/berkayturanci/ai-jury) | 10 | MIT | 2026-12-20 |
| [Zandereins/hydra](https://github.com/Zandereins/hydra) | 5 | MIT | 2026-10-26 |
| [SebastianElvis/senate](https://github.com/SebastianElvis/senate) | 4 | none | 2026-08-05 |
| [octanevz/codex-debate](https://github.com/octanevz/codex-debate) | 4 | MIT | 2026-08-05 |
| [slior/dialectic](https://github.com/slior/dialectic) | 4 | MIT | 2026-02-14 |
| [mattferry/tribunal](https://github.com/mattferry/tribunal) | 1 | MIT | 2026-07-15 |
| [lucaszhouc/tribunal-skill](https://github.com/lucaszhouc/tribunal-skill) | 0 | MIT | 2026-09-02 |
| [OSideMedia/model-council](https://github.com/OSideMedia/model-council) | 0 | MIT | 2026-12-07 |
| [ember-mind/senate](https://github.com/ember-mind/senate) | 0 | MIT | 2026-07-29 |

### Scientific review and structured analysis (8)

| Repository | Stars | License | Last push |
|---|---:|---|---|
| [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) | 61469 | NOASSERTION | 2026-12-22 |
| [stanford-oval/storm](https://github.com/stanford-oval/storm) | 32080 | MIT | 2025-09-30 |
| [SakanaAI/AI-Scientist](https://github.com/SakanaAI/AI-Scientist) | 15172 | NOASSERTION | 2026-12-09 |
| [SakanaAI/AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | 7657 | NOASSERTION | 2026-12-09 |
| [Burton/Analysis-of-Competing-Hypotheses](https://github.com/Burton/Analysis-of-Competing-Hypotheses) | 112 | GPL-3.0 | 2012-01-08 |
| [bmtrnavsky/storm-fusion-research-pipeline](https://github.com/bmtrnavsky/storm-fusion-research-pipeline) | 8 | MIT | 2026-12-22 |
| [norandom/Skills](https://github.com/norandom/Skills) | 3 | none | 2026-12-20 |
| [SylphxAI/skills](https://github.com/SylphxAI/skills) | 2 | MIT | 2026-11-27 |

### Foundational frameworks and math baselines (7)

| Repository | Stars | License | Last push |
|---|---:|---|---|
| [microsoft/autogen](https://github.com/microsoft/autogen) | 62044 | CC-BY-4.0 | 2026-11-12 |
| [togethercomputer/MoA](https://github.com/togethercomputer/MoA) | 3004 | Apache-2.0 | 2025-01-07 |
| [composable-models/llm_multiagent_debate](https://github.com/composable-models/llm_multiagent_debate) | 567 | none | 2025-04-24 |
| [thunlp/ChatEval](https://github.com/thunlp/ChatEval) | 348 | Apache-2.0 | 2024-10-19 |
| [MraDonkey/DMAD](https://github.com/MraDonkey/DMAD) | 28 | Apache-2.0 | 2025-04-22 |
| [tommasinigiovanni/conclave](https://github.com/tommasinigiovanni/conclave) | 9 | Apache-2.0 | 2026-03-20 |
| [zensation-ai/voteworth](https://github.com/zensation-ai/voteworth) | 0 | Apache-2.0 | 2026-12-17 |


### Hosted products and papers (no single repository)

| Rival | Form | Verified capability | Verified limit |
|---|---|---|---|
| `llmcouncil.ai` | Hosted SaaS | Karpathy-style council: independent answers, anonymous peer ranking, chairman synthesis; exports Word/PDF/PPTX/Excel; published a large paired-judgment study on self-preference | Paid ($1 / $25 / $200 per month), closed pipeline; targets *self-preference* bias, not error correlation, asymmetric TPR/TNR, BTS, or legal gatekeeping |
| `council-ai.app` | Hosted SaaS | 21-30 models across 9 labs, parallel fan-out, moderator synthesis, numeric consensus score, anonymized synthesis, personal RAG, hosted MCP server, memory import | Paid ($19.99 / $39.99 / $99.99 per month), hosted and closed; no published correlation/calibration math |
| `Suprmind` | Hosted SaaS | Five AIs, six modes (sequential, super-mind, debate, red team, research symphony, first principles), Disagreement/Correction Index, Adjudicator decision briefs, Decision Validation Engine | Paid, hosted, closed; sequential modes risk anchoring; no published statistical correction |
| PoLL / RoPoLL | Research method | Panel-of-LLM-judges aggregation; RoPoLL replaces the mean with the geometric median, which has the optimal 1/2 finite-sample breakdown point and beats PoLL by ~19% at matched compute under corruption | Aggregation method only - no courtroom procedure, no discovery, no record artifact |
| Bayesian Truth Serum for LLMs | Research paper (ICML 2026) | BTS meta-prediction as a **calibration** signal: it lowered expected calibration error by 21-32% versus majority vote | It did **not** improve accuracy: every BTS variant was significantly worse than majority vote on 871 code-review items |

## 3. Synthesis: what the field has actually converged on

1. **The Karpathy pattern is the default**: fan out independent answers, anonymize them, have models peer-rank, then synthesize. Most council tools are variations of this three-stage loop.
2. **Model diversity is the field's main defense against correlated error** - but almost nobody measures the correlation. The 2026 research moved from "add more agents" to "how much independent information do agents actually carry", and the measured answer is sobering: ten judges can be worth ~3.5 (CorrFilter), and five agents can behave like 1.2-1.8 (independent 2026 measurements). Jain et al. add the other half: judges accept valid output at >96% TPR but reject invalid output at <25% TNR.
3. **Code review is where the engineering effort concentrates.** Most agent-debate projects are PR/diff councils, not general epistemic tribunals.
4. **Multi-model councils mostly optimize product surface** (hosted UX, RAG, MCP, exports), not statistical warrant.
5. **BTS is a calibration tool, not a vote booster.** The ICML 2026 result supports using it as a diagnostic - which is exactly how COURT uses it (the crowd-sycophancy check), while the verdict is driven by the asymmetric TPR/TNR posterior.
6. **Robust aggregation is now table stakes in the literature** (RoPoLL), and almost no product implements it.

**Implication.** COURT's thesis - decorrelate, correct agreeableness asymmetry, audit omissions, keep a reproducible record - is aligned with where the research moved. The risk is not the idea; it is execution, model diversity, and empirical evidence on real data.

## 4. Where COURT leads

| Front | Evidence in this repository |
|---|---|
| Integrated epistemic stack in one skill | Correlation discounting + Jain asymmetry + BTS diagnostic + fatal-defect veto + consensus override; no verified rival combines them |
| Legal-epistemic procedure | Burden of production/persuasion, Fact/Method/Law separation, admissibility, JMOL-style override, unrepresented-user Registrar |
| Dynamic panel and researched blueprint | Jury synthesized per matter from `blueprint.json`; domain rules researched, never hardcoded |
| Universal vs. legal output | Field-native vocabulary in universal mode; court framing preserved in legal mode |
| Auditable record artifact | Plain files as truth plus a self-contained offline `docket.html` |
| License and access | MIT, zero API keys, zero dependencies, runs inside the agent you already have |
| Math audit | 58-test suite and a reproducible synthetic calibration benchmark (see `tests/`, `benchmarks/`) |

## 5. Where the strongest rivals lead

| Front | Leader(s) | Gap to COURT |
|---|---|---|
| True cross-vendor model diversity | karpathy/llm-council, 0xNyk, ai-jury, council-ai.app, llmcouncil.ai, Suprmind | COURT now assigns seats across a declared model roster (`--models`, `roster`); it still cannot call other vendors itself |
| Hard external verification | Imbad0202 (citation API gate), ilyautov (verbatim quote verification), mattferry (fabrication refutation) | COURT now audits provenance structurally and can check URL reachability, but does not verify that a source supports its claim |
| Empirical calibration on real data | RoPoLL, truth-serum-debate, llmcouncil.ai, voteworth | COURT now has an outcome ledger (`outcome`, `calibration`); no labeled dataset exists yet |
| Robust geometry | RoPoLL (geometric median, 1/2 breakdown) | COURT now reports a RoPoLL-style robust center as a diagnostic, but the verdict still uses the mean |
| Production integrations | council-ai.app (RAG, MCP), Suprmind (knowledge graph, DVE), deployhq/ai-jury (CI gating) | COURT now has a CI decision gate (`gate`); no hosted RAG or MCP |
| Community and distribution | Imbad0202 (61k stars), karpathy (27.8k), microsoft/autogen (62k) | COURT is new (0 stars at verification time) |

## 6. What this research changed in the engine

- **RoPoLL-style robust evidence center**: `tally.json` now reports the median and trimmed-mean log-odds delta plus a robust posterior, with a 1/2 breakdown point against one-sided outlier reviewers. The verdict remains the calibrated mean; the robust center is a visible cross-check.
- **`court.py verify-sources`**: a deterministic provenance audit of `blueprint.json` (required fields, duplicate/non-web URLs, methodology lists, disclosed `[UNVERIFIED-NO-WEB]` gaps) with an explicit `--fetch` opt-in for live URL reachability.
- **Model-diversity plumbing**: each synthesized panel seat can carry a `model_family_hint`, and the skill instructs spreading jurors across model families when the harness allows it.
- **Model roster** (`init --models`, `court.py roster`): balanced round-robin assignment of panel seats across model families, recorded per seat and injected into jury briefs.
- **Outcome ledger** (`court.py outcome`, `court.py calibration`): a run's real-world truth is recorded and Brier/accuracy are reported over time - the path from a synthetic benchmark to a real labeled calibration set.
- **Decision gate** (`court.py gate`): exit code 2 on failing verdicts or a minimum posterior, for CI and merge blocking.
- **Calibration evidence**: `tests/test_calibration.py` and `benchmarks/calibrate.py` measure the math instead of asserting it.

## 7. The "defeat every rival" standard

No repository wins every axis at once, and claiming otherwise would be exactly the kind of uncalibrated confidence COURT exists to reject. The workable standard is a scoreboard that is defended front by front:

| Front | Position after this work |
|---|---|
| Epistemic/anti-sycophancy integration | **Lead** - unique verified combination |
| Legal procedure and record artifact | **Lead** - no verified rival implements the full layer |
| Zero-key, local, MIT usability | **Lead** versus hosted councils |
| Math robustness | **Parity with the literature** - RoPoLL center added; proofs remain theirs |
| Real-data calibration | **Path built** - outcome ledger and historical report; still no labeled data |
| Cross-vendor diversity | **Mechanism built** - roster assignment and brief hints; actual diversity depends on the harness |
| Deterministic claim verification | **Behind** - provenance audit, not claim entailment |
| Product surface (RAG/MCP/UI) | **Behind** hosted products by design; a CI gate now exists |
| Community | **Behind** - early |

To hold this position: keep the math tests green, run the benchmark in CI, add real labeled calibration data when available, and prefer model diversity whenever the harness permits it. A rival is "defeated" on a front when a user choosing between us on that front has a documented reason to choose COURT - not when a table says so.

## 8. Honest verdict

On the specific niche COURT claims - an epistemology-first, anti-sycophancy tribunal with a researched jury, a legal layer, and an auditable offline record - it is the only entry that fuses the whole stack, and the strongest rivals are single-axis tools: councils with model diversity, review bots with verification, or math libraries with proofs. Across the broader field it does **not** currently defeat every rival on every dimension: model diversity, real-data calibration, and external verification are genuine deficits.

The defensible claim is narrower and stronger: **COURT is the most complete open epistemic-tribunal blueprint, and its math is now tested and benchmarked rather than asserted.** The next decisive step is a labeled, real-data calibration set.

## Sources

- Live GitHub GraphQL metadata, queried 2026-12-22.
- [Jain et al., *Beyond Consensus*, arXiv:2510.11822](https://arxiv.org/abs/2510.11822)
- [*Agreement Overstates Evidence*, arXiv:2609.22512](https://arxiv.org/abs/2609.22512)
- [Acharya et al., *RoPoLL*, arXiv:2606.30931](https://arxiv.org/abs/2606.30931)
- [Liu, *Bayesian Truth Serum for LLMs?*, ICML 2026](https://openreview.net/forum?id=p71WQTxxKz)
- [llmcouncil.ai pricing](https://llmcouncil.ai/pricing) | [council-ai.app](https://council-ai.app/ai-council) | [suprmind.ai](https://suprmind.ai/hub/features)
