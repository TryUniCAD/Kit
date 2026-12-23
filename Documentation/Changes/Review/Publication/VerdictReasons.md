# Read the reason for a review decision

The PR review and its check summary show the verdict and a short reason before the verification details.
An approval explains why the change qualifies and keeps any advisory suggestions visible.
A change request identifies the highest priority blocker.
The report keeps the assessment, grouped findings, source links and applicable diff conversations.
When a draft, conflict, missing input or scope mismatch prevents approval, the report identifies that condition.

An unscored report cannot approve code.
If the reviewer returned no valid assessment, the report gives a reason and a recovery step.
It omits the empty findings section.
An incomplete assessment or a low rating without a blocking finding also stays unscored in the public report.
The workflow retains the original valid assessment and any findings.
It records a null score for a missing assessment.
The model must still return an integer score.

Read the selected file count and excerpt limits to understand coverage.
Open the verification details to check the revision.
Use the workflow artifacts for execution and spending information.
This change preserves the admission limits, approval threshold, reviewer identity checks and mention receipts.
It does not deploy the protected workflow or change past reviews.

## One attempt

The scoped client sends one Responses request over HTTPS without a WebSocket upgrade.
The [pinned client](https://github.com/openai/codex/blob/ccf9be8cc458bd6b8336fe84d68d8893f2691a5e/codex-rs/core/src/client.rs#L2728-L2761) selects this transport when the provider disables WebSockets.
The provider, account, model, input and execution limits stay the same.
Request and stream retry limits remain zero.
The client also disables [automatic reconnection](../../../Gotchas/Review/Runtime/Diagnostics/ConnectionRetries.md) before the first request.

The host recognizes safe failure categories in client events and standard error.
An [empty output file](../../../Gotchas/Review/Security/EmptyAuthFailureOutput.md) preserves the failure reason.
The report links to the workflow run. Raw event messages stay private.
Use `assessment_available` in `Diagnostics.json` to distinguish a returned assessment from a failure notice.
Approval still requires validation against the reviewed revision.

## Evidence

The [review of PR 600](https://github.com/TryUniCAD/Kit/pull/600#pullrequestreview-6487693715) gave revision `9dc17af587c915882d811988bd52c4b86008df4d` a score of 3/5.
[Run 51449427380](https://github.com/TryUniCAD/Kit/actions/runs/51449427380) recorded one failed turn, zero completed turns and zero reviewer messages.
The [published score came from the fallback](../../../Gotchas/Review/Publication/UnscoredReview.md).

The [earlier](https://github.com/TryUniCAD/Kit/actions/runs/51450893211) and [later](https://github.com/TryUniCAD/Kit/actions/runs/51455858903) runs on PR 759 recorded the same absence of a completed turn.
The [protected review of this change](https://github.com/TryUniCAD/Kit/actions/runs/51456826362) used the old publisher and had the same outcome.
The records establish an early failure. They do not identify the provider error or establish a transport cause.

[Reviewer process compatibility](https://github.com/TryUniCAD/Kit/actions/runs/51456777485/job/159011829372) passed on `041ef020adae43de2377ecfe1971293708416102` before the transport change.
The extended process cases exercise private error handling, report validation and publication.
The container case uses the pinned client and a controlled service with no external network.
The [process checks](https://github.com/TryUniCAD/Kit/actions/runs/51459087309/job/159019542801) passed on `5db90d953bfbbd2029d0877310476d727407d40b`.
The [protected run](https://github.com/TryUniCAD/Kit/actions/runs/51459172199) still used the previous policy and returned no assessment.

On macOS, the pinned client ran with fake credentials and only loopback network access.
The updated scoped arguments (Git blob `29d4f299644fdfd6e26ca2342a82af6ce91d1b46`) stopped after one rejected TLS handshake.
The local HTTPS server received one request each for a valid assessment, an unavailable service and an interrupted stream.
Only the valid assessment approved the fixture.
The test used the native client in place of the container. Container acceptance remains a merge queue check.
Protected execution needs separate verification after deployment.
The [planning register](../../../Planning/Links.json) tracks `ReviewerVerdictReasons` under `ReviewerPresentation`.
