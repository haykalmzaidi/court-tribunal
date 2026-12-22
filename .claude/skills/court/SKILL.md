---
name: court
description: Epistemology-first, anti-sycophancy tribunal for real cases and real-world claims. Use when the user wants a claim, dispute, paper, decision, or question put on trial with an adversarial jury and a calibrated verdict.
license: MIT
---

# court

This is a portable entrypoint. The complete skill ships in this repository at `.opencode/skills/court/` (`SKILL.md`, `court.py`, `jurors.json`).

## How to run it

1. Read `.opencode/skills/court/SKILL.md` in full and follow it exactly.
2. Treat `.opencode/skills/court/` as this skill's base directory: every reference to `court.py`, `jurors.json`, or a relative path resolves there.
3. Run `court.py` from the user's working directory so trial records land in `<cwd>/.court/`.
4. If the canonical folder is missing (standalone install), reinstall the full skill from the COURT repository with `python install.py --tool claude --scope global --force`.
