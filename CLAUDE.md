# CLAUDE.md

@AGENTS.md

## Claude Code notes

- The court skill is exposed at `.claude/skills/court/` as a thin entrypoint to the canonical skill in `.opencode/skills/court/`.
- Invoke it as `/court`, or let Claude load it when a task matches its description.
- Trial records are written under `.court/<run-id>/` in the working directory. Regenerate the offline docket with `python .court/docket_gen.py .court/<run-id>`.
- For a standalone (global) install that does not depend on this repository, run `python install.py --tool claude --scope global --force` from the repository root.
