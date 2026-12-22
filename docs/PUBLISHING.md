# Publishing and SEO

This document is the launch checklist for the public GitHub release: the exact metadata to paste, the commands to push, and the work that actually moves a Google ranking.

> **Ownership note:** an AI cannot own a repository or hold a GitHub account. The repository content is ready, but the final push must run under the account that controls the GitHub namespace. Once authenticated, everything below is copy-paste.

## Recommended identity

| Field | Value |
|-------|-------|
| Repository name | **`court-tribunal`** |
| Alternatives | `ai-court`, `court-agent-skill` (the upstream project is `court-skill`) |
| Display title | **COURT - an epistemology-first AI tribunal** |
| License | MIT |

### Description (paste into the repo's About box)

```text
AI tribunal for adversarial multi-agent deliberation: a researched jury, calibrated Bayesian math, and an offline court docket. An Agent Skill (SKILL.md) for OpenCode, Claude Code, Codex, Cursor, Gemini CLI, Copilot, and any AGENTS.md tool.
```

This is keyword-front-loaded ("AI tribunal", "multi-agent", "Agent Skill", every supported tool) and stays under GitHub's 350-character limit.

### Topics (all 20)

```text
ai-agents, llm, multi-agent, agent-skills, ai-tribunal, ai-court, jury-simulation, anti-sycophancy, epistemology, bayesian-calibration, decision-making, critical-thinking, legal-ai, legal-tech, simulation, prompt-engineering, claude-code, codex, opencode, python
```

### Social preview

Upload a 1280×640 PNG (GitHub: Settings → Social preview). Keep the COURT wordmark, the tagline "An epistemology-first AI tribunal", and the tool names legible at thumbnail size. A monochrome, court-document aesthetic matches the product.

## Push

```powershell
# 1. Authenticate (opens the browser; requires the account that owns the namespace)
gh auth login

# 2. From the repository root
gh repo create court-tribunal --public --source . --remote origin --push `
  --description "AI tribunal for adversarial multi-agent deliberation: a researched jury, calibrated Bayesian math, and an offline court docket. An Agent Skill (SKILL.md) for OpenCode, Claude Code, Codex, Cursor, Gemini CLI, Copilot, and any AGENTS.md tool."

# 3. Set topics (all 20)
gh repo edit --add-topic ai-agents,llm,multi-agent,agent-skills,ai-tribunal,ai-court,jury-simulation,anti-sycophancy,epistemology,bayesian-calibration,decision-making,critical-thinking,legal-ai,legal-tech,simulation,prompt-engineering,claude-code,codex,opencode,python
```

If the repository already exists:

```powershell
git remote add origin https://github.com/<owner>/court-tribunal.git
git push -u origin main
gh repo edit --add-topic ...
```

## SEO: what actually ranks

Google ranks **pages**, and a GitHub repository page is a page. The ranking surface is:

1. **The repository name** in the URL and title.
2. **The description** (About box) - the strongest on-page signal you control.
3. **Topics** - GitHub's internal search plus structured page metadata.
4. **README text** - headings, repeated phrases, and links.
5. **Backlinks** - other sites linking to the repo. This is the big one.

Already applied in this repository:

- A descriptive README H1 and section headings that use the phrases people search: *AI tribunal, LLM jury, multi-agent, anti-sycophancy, Agent Skill, Claude Code, Codex, OpenCode, Cursor, Gemini CLI, legal AI simulator, Bayesian calibration*.
- A compatibility matrix and per-tool install instructions, so long-tail queries ("court skill for codex", "AI jury simulator for Claude Code") find matching text.
- Machine-readable `SKILL.md` metadata (`name`, `description`, `license`) and an MIT `LICENSE`.
- `docs/` pages with stable, linkable content.

Do next:

- [ ] Set the description and all 20 topics above.
- [ ] Upload the social preview image.
- [ ] Pin the repository on the profile.
- [ ] Cut a `v2.0.0` release with notes (Releases page → Draft a new release). Releases create an extra indexed page.
- [ ] Submit the repo to relevant awesome lists (`awesome-ai-agents`, `awesome-claude-code`, `awesome-llm-apps`, ...) - each merge is a durable backlink.
- [ ] Write one launch post (dev.to / Medium / Reddit / Hacker News) that links the repo. One good backlink beats ten keyword repeats.
- [ ] Optionally enable GitHub Pages for `docs/` and add an `index.md`, then submit the sitemap in Google Search Console. Pages is a real website property you can verify; `github.com/...` is not yours to verify.
- [ ] Check indexing after a week: Google `site:github.com/<owner>/court-tribunal`.

Avoid keyword stuffing, hidden text, or fake stars - GitHub and Google both penalize it, and the project's own ethos is against it.

## Licensing and attribution

`LICENSE` keeps the upstream MIT notice (Alex Chen, `court-skill`) and adds the COURT authors. Keep both if you re-publish. The README's *Lineage and credits* section satisfies the attribution norm; the license text satisfies the legal requirement.

If you want the copyright line to name a person or organization instead of "The COURT authors", edit `LICENSE` before the first public release.
