# CLI reference

All trial state lives in `.court/` under the current working directory. Every command after `init` resolves the active run through `.court/LATEST`.

```bash
python .opencode/skills/court/court.py <command> [options]
```

| Command | Purpose |
|---------|---------|
| `plan` | Preview trial size (sub-agent calls) before opening a run |
| `init` | Open a run from a neutralized case record |
| `prompts <phase>` | Generate the brief for every pending job in a phase and list them in waves |
| `check <phase>` | Verify which jobs in a phase are complete or missing |
| `next` | Advance/inspect the trial; runs the tally before the judge phase |
| `tally` | Recompute the calibrated tally for the active run |
| `render` | Write `VERDICT.md` and print the final ruling |
| `verify-sources` | Audit `blueprint.json` provenance; optionally check source URLs live |

Phases, in strict order: `discovery` → `opening` → `rebuttal` → `jury` → `judge`.

## `plan`

| Flag | Values | Default | Meaning |
|------|--------|---------|---------|
| `--jury N` | 3–12 | 12 | Orthogonal jurors |
| `--quick` | - | off | Shortcut for a 6-juror panel |
| `--standard S` | `exploratory`, `preponderance`, `clear-convincing`, `beyond-doubt`, `auto` | `auto` | Burden threshold |
| `--inquiry T` | `auto`, `adjudication`, `open_research` | `auto` | Claim adjudication vs. research synthesis |
| `--posture P` | `auto`, `formal`, `informal` | `auto` | Compiled dossier vs. ordinary-user account |
| `--mode M` | `auto`, `legal`, `universal` | `auto` | Legal dispute vs. any other real-world domain |

## `init`

| Flag | Required | Meaning |
|------|----------|---------|
| `--case-file PATH` | yes | The neutralized case record (see [`CASE-FORMAT.md`](CASE-FORMAT.md)) |
| `--panel-file PATH` | no | Supply a pre-built JSON juror panel instead of dynamic synthesis |
| `--domain "..."` | no | Scope hint for the Discovery panel |
| `--standard S` | no | Same values as `plan` |
| `--inquiry T` | no | Same values as `plan` |
| `--posture P` | no | Same values as `plan` |
| `--mode M` | no | Same values as `plan` |
| `--jury N` / `--quick` | no | Panel size |
| `--seed S` | no | Deterministic seed for panel fallback sampling |
| `--tpr X` | no | Override the asymmetric true-positive-rate prior (default `0.94`) |
| `--tnr X` | no | Override the true-negative-rate prior (default `0.78`) |
| `--rho-floor X` | no | Minimum inter-juror correlation floor (default `0.15`) |

Explicit flags override auto-detection; `auto` inspects the case text.

## `prompts` / `check`

```bash
python court.py prompts discovery   # gatekeeper brief(s)
python court.py prompts opening     # prosecution + defense
python court.py prompts rebuttal    # prosecution + defense
python court.py prompts jury        # juror-01 .. juror-N
python court.py prompts judge       # arbiter
python court.py check jury
```

`prompts` writes each brief into `<run>/briefs/` and prints the jobs in waves of up to six. Complete one wave before starting the next.

## `next`

```bash
python court.py next
```

Reports the current phase, pending jobs, and the next command to run. Before the judge phase it computes the tally (effective sample size, correlation filter, Bayesian posterior, Bayesian Truth Serum, veto and JMOL audit).

## `tally` / `render`

```bash
python court.py tally    # recompute <run>/tally.json
python court.py render   # write <run>/VERDICT.md and print the ruling
```

`render` requires every phase to be complete; it prints `_The Arbiter has not ruled yet._` if the judge brief is missing.

## `verify-sources`

```bash
python court.py verify-sources                          # active run's blueprint.json, offline
python court.py verify-sources --file path/to/blueprint.json
python court.py verify-sources --fetch --timeout 10     # also request each source URL
```

Checks every `sources[]` entry for `title`, `url`, `version_or_date`, and `establishes`; rejects non-web URLs and duplicate URLs; validates the methodology lists; and requires `unverified_caveats[]` whenever `web_verified` is false. Exits `1` on any problem.

`--fetch` is the engine's only network path, and it is strictly opt-in: it requests only the URLs already present in the blueprint and reports reachability (it never edits the blueprint).

## Standards of proof

| Standard | Prior | Warrant threshold | Typical use |
|----------|-------|-------------------|-------------|
| `exploratory` | 0.50 | 0.50 | Screening; open research synthesis |
| `preponderance` | 0.40 | 0.55 | General adjudication; civil/factual matters |
| `clear-convincing` | 0.30 | 0.75 | Empirical or scientific claims; high-stakes strategy |
| `beyond-doubt` | 0.20 | 0.90 | Safety-critical, clinical, regulatory, irreversible |

## Examples

```bash
# A 12-juror civil viability check for an unrepresented user
python court.py plan --jury 12 --standard preponderance
python court.py init --case-file .court/case.md --mode legal --posture informal
python court.py next
python court.py prompts discovery

# A quick open-research synthesis
python court.py init --case-file .court/case.md --mode universal --inquiry open_research --standard exploratory --quick

# Regenerate the offline docket for the active run
python .court/docket_gen.py .court/<run-id>
```
