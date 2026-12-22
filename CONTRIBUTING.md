# Contributing to COURT

Thanks for helping. COURT is an adversarial simulator, so the fastest way to contribute is to bring a real problem, a failing command, or a sharper argument - not polish.

## Ground rules

1. **Real, non-fictional inputs only.** Don't add invented cases, parties, citations, or statutes. Missing facts stay marked as missing (`[UNSTATED / SILENCE]`, `[UNCOLLECTED-REAL-ARTIFACT]`, `[UNVERIFIED-NO-WEB]`).
2. **Standard library only.** The engine (`court.py`, `docket_gen.py`, `install.py`) must run on Python 3.10+ with no third-party packages.
3. **Plain files are the source of truth.** `docket.html` is a regenerated sidecar; never make it an input.
4. **Never commit private trial records.** `.court/<run-id>/`, `case*.md`, `LATEST`, and generated dockets are git-ignored - keep it that way.
5. **Preserve attribution.** The upstream MIT notice stays in `LICENSE`, and the lineage stays in `README.md`.

## Before you open a PR

```bash
python -m unittest discover -s tests -v
python -m py_compile ".opencode/skills/court/court.py" ".court/docket_gen.py" "install.py"
```

Add a test under `tests/` for any behavior change. If you touched a skill document, also sanity-check that its paths still match the repository layout.

## Good first contributions

- Add an epistemic archetype to `.opencode/skills/court/jurors.json` (with `id`, `name`, `epistemic_family`, `method`, `lens`, `falsification_focus`, `mandatory_checks`).
- Improve a brief in `court.py::brief_text` for a real failure mode you observed.
- Add a compatibility entry for a tool that reads `SKILL.md` or `AGENTS.md`.
- Improve the docket renderer's Markdown coverage (tables, nested lists, footnotes) with a test.
- Sharpen the docs in `docs/`.

## Style

- Match the surrounding code: plain functions, module-level constants, no new dependencies.
- Keep the austere docket aesthetic: black on white, serif, square corners, no color or animation.
- Commit messages: short imperative subject (`fix: ...`, `feat: ...`, `docs: ...`), one logical change per commit.

## Reporting bugs and security issues

- Functional bugs: open an issue with the command, the tool, the OS/Python version, and the smallest non-private reproduction.
- Security problems: follow [`SECURITY.md`](SECURITY.md) instead of a public issue.

## License

By contributing you agree that your contribution is licensed under the MIT license, inbound = outbound. No CLA is required.
