# GitHub Copilot instructions

Read `AGENTS.md` at the repository root for the full project rules.

The COURT tribunal skill lives in `.opencode/skills/court/` (`SKILL.md`, `court.py`, `jurors.json`). When the user asks for a trial, tribunal, verdict, jury, or an adversarial review of a real case or claim, load `.opencode/skills/court/SKILL.md` and follow it exactly. Treat `.opencode/skills/court/` as the skill's base directory and write records under `.court/<run-id>/` in the working directory.

COURT is a theoretical educational simulator: real, non-fictional inputs only; simulated output only. It is not legal advice.
