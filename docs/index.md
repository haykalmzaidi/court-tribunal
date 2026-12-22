---
layout: default
title: "COURT - Epistemology-First AI Tribunal & Anti-Sycophancy LLM Council"
description: "Put real cases, ideas, papers, and decisions on trial inside Claude Code, Codex, OpenCode, Cursor, Gemini CLI, or GitHub Copilot. Zero API keys, Python stdlib only, Bayesian anti-sycophancy calibration, and offline HTML docket."
---

# COURT - Epistemology-First AI Tribunal & Anti-Sycophancy LLM Council

**Real cases in. Researched adversarial jury out. Every claim on the docket.**

COURT is a free, MIT-licensed **Agent Skill (`SKILL.md`)** and deterministic Python engine that turns your existing AI coding agent into a five-phase adversarial tribunal: **discovery, opening, rebuttal, a dynamically synthesized multidisciplinary jury, and a presiding arbiter**.

- **Zero API keys, zero pip installs:** Python 3.10+ standard library only; runs inside your active agent.
- **Anti-sycophancy mathematics:** Kish effective sample size (`N_eff`), eigen-effective rank, CorrFilter support ratio, Jain asymmetric TPR/TNR log-odds correction, Prelec Bayesian Truth Serum, minority fatal-defect vetoes, and JMOL.
- **Cross-tool portability:** Claude Code, Codex, OpenCode, Cursor, Gemini CLI, GitHub Copilot, and any `AGENTS.md` / `SKILL.md` tool.
- **Universal real domains:** Law, science, medicine, mathematics, engineering, economics, linguistics, history, and open cross-disciplinary research synthesis (`CONDITIONAL_SYNTHESIS`).
- **Offline docket:** Plain `.md`/`.json` records plus a self-contained, read-only `docket.html` mirror.

## Install in one command

```bash
git clone https://github.com/muslim1446/court-tribunal.git
cd court-tribunal
python install.py --tool all --scope global
```

## Documentation

| Page | Covers |
|------|--------|
| [Install guide](INSTALL.md) | Global and project setup for OpenCode, Claude Code, Codex, Cursor, Gemini CLI, and Copilot |
| [CLI flags & proof standards](FLAGS.md) | `plan`, `init`, `prompts`, `check`, `next`, `tally`, `render`, standards of proof, and modes |
| [Case record format](CASE-FORMAT.md) | Neutral third-person `.court/case.md` skeleton, provenance tags, and informal intake posture |
| [Architecture](ARCHITECTURE.md) | Engine lifecycle, data contracts (`state.json`, `blueprint.json`, `panel.json`, `tally.json`), and `docket_gen.py` |

## Links

- [GitHub Repository](https://github.com/muslim1446/court-tribunal)
- [v2.0.0 Release Notes](https://github.com/muslim1446/court-tribunal/releases)
- [Discussions & Q&A](https://github.com/muslim1446/court-tribunal/discussions)
- [Upstream lineage: `alexyc9381/court-skill`](https://github.com/alexyc9381/court-skill)
