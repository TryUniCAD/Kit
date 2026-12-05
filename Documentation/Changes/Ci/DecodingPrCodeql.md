# Conditional pull request CodeQL

GitHub-managed Code Quality does not expose a per-pull-request decoding filter.
The repository workflow `CodeqlPullRequest.yml` replaces that service after rollout.
It retains C#, Java/Kotlin, JavaScript/TypeScript and Python analysis on other pull requests.

The scope job checks out the immutable target-base revision. Its selector reads
`DecodingResearch.json` from that same revision and compares exact base and head
commits. Only the complete eligible decoding path set can skip PR analysis.
Production, writer, mixed, renamed-from-production, planning-only, empty, divergent
and comparisons of 300 files or more retain analysis. Missing trusted selector
or policy retains full analysis; API errors and invalid policy fail the gate.
Binary decoding assets can skip PR CodeQL, but still require full queue acceptance.
The queue selector retains its separate textual-patch requirement.

`PR CodeQL result` fails unless selection succeeds and the selected analysis either
succeeds or is explicitly skipped for decoding scope. CI aggregation requires it.
This user-requested replacement is an exception to assigning slow analysis only
to queue candidates. Queue security workflows and their independent policy remain
unchanged. All findings retain the existing repository classification and artifacts.

## Activation

Keep managed Code Quality enabled until this workflow and trusted selector have
merged, their checks have passed, and the trusted default-branch CI allowlist
recognizes the result. Then an administrator can set Code Quality setup state to
`not-configured` through the supported repository API. Do not disable Actions
CodeQL, queue security scans, or protection requirements. Historical managed
findings remain available. Native project synchronization is pending project access.

## Verification

Process coverage exercises the real selector and CI aggregate commands. Existing
queue binary refusal coverage remains in place. PR selection cases cover eligible
text and binary research, companions, mixed code, renames, writers, invalid or
missing policy, API refusal, oversized and divergent comparisons. Remote CI and
configured review are required before activation; no activation is claimed here.
