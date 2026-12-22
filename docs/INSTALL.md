# Installing COURT

COURT is an [Agent Skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview): a folder containing `SKILL.md`, `court.py`, and `jurors.json`. Install the **whole folder**, never the markdown alone - `court.py` loads `jurors.json` from its own directory.

- **Requirements:** Python 3.10+ and an AI agent that can read files and run shell commands.
- **No API keys, no packages, no network dependency:** the engine uses the Python standard library only. The agent you are already chatting with does the model work.

## One-command install

From this repository:

```bash
# Install for every supported tool, into your user directories
python install.py --tool all --scope global

# Or just one tool
python install.py --tool claude --scope global

# Project-local instead of global (run this inside the target project)
python install.py --tool codex --scope project

# See what would happen first
python install.py --tool all --scope global --dry-run
```

Supported targets: `opencode`, `claude`, `codex` (plus `gemini`, `cursor`, `copilot` notes), or `all`.

## Where each tool looks

| Tool | Project path | User path | Instructions file |
|------|--------------|-----------|-------------------|
| OpenCode | `.opencode/skills/<id>/SKILL.md` | `~/.config/opencode/skills/` | `AGENTS.md` (falls back to `CLAUDE.md`) |
| Claude Code | `.claude/skills/<id>/SKILL.md` | `~/.claude/skills/` | `CLAUDE.md` |
| Codex | `.agents/skills/<id>/SKILL.md` | `~/.agents/skills/` | `AGENTS.md` |
| Cursor | `.cursor/rules/*.mdc` | - | `AGENTS.md` |
| Gemini CLI | - | - | `GEMINI.md` |
| GitHub Copilot | - | - | `.github/copilot-instructions.md`, `AGENTS.md` |

OpenCode also reads `.claude/skills/` and `.agents/skills/` for compatibility, so one install can serve several tools. Sources: [OpenCode skills](https://opencode.ai/docs/skills/), [Claude Code skills](https://code.claude.com/docs/en/skills), [Codex customization](https://learn.chatgpt.com/docs/customization/overview), [Cursor rules](https://cursor.com/docs/rules), [Gemini CLI context files](https://geminicli.com/docs/cli/gemini-md/).

## This repository is already wired

Clone it and open it in your tool of choice - no install step is needed for a session inside the repository:

- OpenCode reads `.opencode/skills/court/` and the `/court` command.
- Claude Code reads `.claude/skills/court/` (a thin entrypoint to the canonical skill).
- Codex reads `.agents/skills/court/` plus `AGENTS.md`.
- Cursor reads `AGENTS.md` and `.cursor/rules/court.mdc`.
- Gemini CLI reads `GEMINI.md`, which imports `AGENTS.md`.
- Copilot reads `.github/copilot-instructions.md` and `AGENTS.md`.

## Activating the skill in another project

Skills are only half the story: the agent also needs to know **when** to use one. Add a short rule to the project's instruction file (`AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`):

```markdown
## COURT
When a task needs adversarial review of a real case, claim, paper, decision, or
research question, load the `court` skill and follow it exactly. Do not invent
missing facts; mark them [UNSTATED/SILENCE] or [UNCOLLECTED-REAL-ARTIFACT].
```

The full rules this repository uses are in [`AGENTS.md`](../AGENTS.md).

## Manual install

```bash
# Claude Code, user-wide
cp -r .opencode/skills/court ~/.claude/skills/

# Codex, user-wide
mkdir -p ~/.agents/skills && cp -r .opencode/skills/court ~/.agents/skills/

# OpenCode, user-wide
mkdir -p ~/.config/opencode/skills && cp -r .opencode/skills/court ~/.config/opencode/skills/
```

On Windows PowerShell:

```powershell
Copy-Item -Recurse ".opencode\skills\court" "$HOME\.claude\skills\court"
```

## Verify

```bash
python .opencode/skills/court/court.py plan --jury 12
# jury of 12 (preponderance standard): 1 discovery/gatekeeper, 2 opening, 2 rebuttal, 12 jurors, 1 judge = 18 sub-agent calls
```

Then start a **new** agent session (skills are discovered at startup) and invoke it: `/court` in OpenCode or Claude Code, `$court` in Codex, or ask for it by name.

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Skill not listed | Restart the session; confirm `SKILL.md` is exactly at `<source>/court/SKILL.md`; confirm it has a `description`. |
| `court.py` cannot find `jurors.json` | Reinstall the entire folder, not just `SKILL.md`. |
| Trial records appear in the wrong project | Run `court.py` from the project root you want `.court/` inside. |
| `python` not found | Install Python 3.10+ and ensure it is on `PATH`. |
| Command works in bash but not PowerShell | Call it as `python court.py ...` rather than `./court.py`. |

## Update / uninstall

```bash
# Update (replaces the installed copy)
python install.py --tool all --scope global --force

# Uninstall
rm -rf ~/.claude/skills/court ~/.agents/skills/court ~/.config/opencode/skills/court
```
