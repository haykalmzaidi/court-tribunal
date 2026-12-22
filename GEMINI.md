# GEMINI.md

@./AGENTS.md

## Gemini CLI notes

- Gemini CLI loads `GEMINI.md` by default. To also auto-load `AGENTS.md`, set `context.fileName` to `["AGENTS.md", "GEMINI.md"]` in `.gemini/settings.json` (or `~/.gemini/settings.json`).
- The COURT tribunal skill lives at `.opencode/skills/court/` (`SKILL.md`, `court.py`, `jurors.json`). Ask Gemini to read `SKILL.md` and follow it when you want a tribunal run.
- Trial records are written under `.court/<run-id>/` in the working directory.
