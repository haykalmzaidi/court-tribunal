# Case record format

Every run starts from one plain markdown file: `.court/case.md` (or any path passed to `init --case-file`). It is the **neutralized, third-person record** of a real case, claim, paper, or question - never the user's raw first-person advocacy.

## Rules

1. **Real, non-fictional input only.** No invented parties, facts, dates, citations, or provisions.
2. **First line is the proposition.** The engine reads the first non-empty line as the proposition under test and reuses it verbatim in `VERDICT.md`. Write one neutral sentence, no urgency, no flattering adjectives.
3. **Third person.** "The Proponent proposes..." or "Whether, on the record supplied..." - not "I want..." or "Should I...?".
4. **Preserve provenance.** What the record establishes, what the user merely asserts, and what is missing must stay distinguishable.
5. **Never fill gaps.** Do not resolve unstated prerequisites on the user's behalf. Silence stays visible as silence.
6. **No critique, no endorsement.** The record is neutral; the tribunal argues later.

## Provenance tags

The pipeline (and the posture auto-detector) understands these markers:

| Tag | Meaning |
|-----|---------|
| `[VERIFIED / RECORD]` | Backed by a verifiable observation, document, or external source |
| `[USER-ACCOUNT]` | The Proponent's own narrative, not yet corroborated |
| `[REPRESENTATION-OR-SUBMISSION-CLUE]` | Lawyer/no lawyer, notice, police report, filing |
| `[REGISTRATION-OR-VENUE-CLUE]` | Court/agency registration, forum, docket |
| `[UNCOLLECTED-REAL-ARTIFACT]` | A real document that exists but has not been supplied |
| `[UNVERIFIED-NO-WEB]` | A governing rule that could not be verified online |
| `[UNSTATED / SILENCE]` | Unknown because the record is silent |
| `[asserted without source]` | A number or claim with no provenance |
| `[POSTURE: FORMAL]` / `[POSTURE: INFORMAL]` | Explicitly force the trial posture |

Posture is auto-detected from the text (`no lawyer`, `unrepresented`, `not registered`, `[user-account]`, `no dataset`, ... versus docket numbers, exhibits, affidavits, DOIs, arXiv IDs, datasets, and similar formal signals). `--posture` on the command line always wins.

## Recommended skeleton

```markdown
Whether, on the real factual account supplied by [party role] in [place], [a
cognizable claim/defence exists under the law of X] / [the submitted work meets
the standards of field Y] / [the evidence supports the proposition Z].

## Jurisdiction & Posture
- Real case; jurisdiction: ...
- Posture: informal (no compiled dossier, no lawyer, nothing filed)
- Standard: preponderance; Jury: 12
- Source boundary: no dataset or exhibits supplied

## Proposition under test
[Optional restatement, if the first line is long.]

## Proponent's Account [USER-ACCOUNT]
- What the proponent says happened, in their own terms.
- What they want decided.

## Canonical Fact & Constraint Inventory
- Dates, amounts, parties, mechanisms, prior attempts, budgets, deadlines.
- Separate [VERIFIED / RECORD] from [asserted without source].

## Evidence on hand
- Messages, receipts, transfers, medical visits, CCTV, witnesses, filings...
- Mark anything that exists but is not supplied as [UNCOLLECTED-REAL-ARTIFACT].

## Representation & Registration
- [REPRESENTATION-OR-SUBMISSION-CLUE]: neither side has counsel / opponent has counsel...
- [REGISTRATION-OR-VENUE-CLUE]: nothing filed / police report only / summons received...

## Constraints
- Budgets, time limits, language, location, irreversibility.

## Unstated / Silence
- [UNSTATED / SILENCE] What the record does not say and why it matters.
```

## Privacy

`.court/` run records can contain sensitive case material. They are git-ignored by this repository and should never be committed or published. Only share a run directory deliberately.
