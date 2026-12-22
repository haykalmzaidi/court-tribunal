# Security policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 2.x (`main`) | Yes |
| 1.x | No |

## Reporting a vulnerability

Please do **not** open a public issue for a security problem.

Use GitHub's private reporting: open the repository's **Security** tab and choose **Report a vulnerability** (private security advisory). Include:

- what you found and why it matters,
- the smallest reproduction (command, file, or case input),
- the affected tool and OS/Python version,
- any suggested fix.

You can expect an acknowledgement within a few days and a fix or a documented decision as fast as the maintainers can manage. Credit will be given in the advisory unless you prefer otherwise.

## Threat model

COURT is a local skill: an agent reads case files and runs a local Python engine.

In scope:

- **Prompt injection** through case files, briefs, or tool output that hijacks the agent.
- **Path traversal / arbitrary write** outside `.court/` caused by the engine.
- **XSS or script injection** in the generated `docket.html` (it is meant to be safe to open offline).
- **Data exfiltration**: the engine makes no network calls by default; the only network path is the explicit `verify-sources --fetch` opt-in, which requests only the source URLs already in your blueprint. Any other network access is a finding.
- **Unsafe deserialization** or crashes on malformed JSON input.

Out of scope:

- The accuracy or persuasiveness of a simulated verdict (that is the product, not a vulnerability).
- A user voluntarily pasting sensitive case material into a run folder.
- Vulnerabilities in the host agent or in Python itself.

## Handling sensitive records

Trial records can contain private case material. They live under `.court/` and are git-ignored. Sanitize before sharing a run in an issue.
