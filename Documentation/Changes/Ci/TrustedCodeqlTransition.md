# Bounded trusted CodeQL transition

The trusted PR CI verifier can admit one exact CodeQL workflow transition for
PR #601 after checking repository, branch, head, live default branch, merge
parents, workflow blobs and protected policy objects, including both sides of the target's merge-queue selection and
review input reader changes. That transition selects
full analysis. Every other changed workflow still fails closed, and all existing
analysis, findings, publication, review and queue gates remain in force.

[The operator record](../../../Reference/Operations/TrustedCodeqlTransition.md)
identifies the temporary pins, ownership and removal condition. The accepted
workflow file itself is unchanged in this PR. If the target head or any pinned
policy object changes, the transition refuses until a separately reviewed update.

Verification used an actual GitHub synthetic merge ref and live PR readback, plus
child-process compatibility scenarios for accepted, changed, missing, truncated,
failed and racing provenance. Hosted checks, approval and merge-group acceptance
remain required; this change does not establish a passing target scan.

The process fixture now receives JSON exclusively through stdin and refuses file-path arguments. Its driver passes both acceptance cases, 28 provenance/API/race refusals, and the extra-argument refusal. See the [fixture boundary gotcha](../../Gotchas/Ci/Analysis/StdinFixtureBoundary.md). This repairs the reported JavaScript path injection without changing the verifier, scan coverage or trust conditions; fresh hosted analysis remains required.

The target pin was refreshed to `5472526141539535a26fd1fa86499efd92f70c1d` after
its preceding revision changed only source-closure and generated planning
documentation. The live synthetic merge `6536145053a387b1bcf0a0d4855710db60bfa476`
had the expected main and target parents. Both workflow blobs and all protected
object IDs remained unchanged. Process checks reject the former target head and
a changed target SHA. Current-head CI, review and target acceptance remain required.
