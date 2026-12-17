# Trusted CodeQL transition

Task `TrustedCodeqlTransition` is in progress. Owner: Stephen316; agent: Codex
T3 on `codex/trusted-codeql-stage-one`; runner: OpenAI. The scope is a temporary
trusted verifier for the exact workflow transition in PR #601. Its dependency is
the accepted default-branch policy and the exact PR head named below. Delivery
is [PR #611](https://github.com/TryUniCAD/Kit/pull/611), superseding [PR #610](https://github.com/TryUniCAD/Kit/pull/610); its project item is `PVTI_lADOFJcHKs4BtfoKzhRryDU`.
Exit requires process-boundary refusal checks, actual current-head CI and
configured approval. Candidate queue acceptance remains separate.

The verifier permits the changed workflow only for PR #601 head
`5472526141539535a26fd1fa86499efd92f70c1d`, with accepted workflow blob
`b93a1bb8f213cb967b52ce32153b53d3971c82e5` and proposed blob
`d036869ab47cb45a81580d535614e9e4a387bb45`. It checks the current default
branch, both merge parents, live PR identity, and pinned policy objects at the
accepted and synthetic merge revisions. The target also changes the merge-queue
selection workflow and review input reader: their exact accepted and candidate
blob IDs are independently pinned. The transition always requires full PR
CodeQL analysis. A changed head or pinned policy refuses the transition; update
the trusted policy through a separately reviewed change. Remove this temporary
exception after the new workflow becomes the accepted default.

Do not infer success from the verifier. All five language analyses, published
SARIF, findings enforcement, independent review, CI aggregation and native
queue gates remain required. The previous scan and review do not establish
results for the new workflow. GitHub API responses and live refs are not read
atomically; downstream current-head and aggregation checks remain necessary.

Local process verification at `6014942167026960612c0e25bcae9be1d4cf5fe9` passed 83 selector and transition cases. The live PR #601 merge ref had the expected parents and protected object IDs. Hosted CI and actual current-head approval are not established by that evidence.
