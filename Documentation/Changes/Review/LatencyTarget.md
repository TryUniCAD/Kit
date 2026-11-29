# Keep queued reviews valid beyond the latency target

Repository-policy administrator jdharcourt explicitly changed five minutes from a hard deadline to a response-time target.
The request was: “it should not time out even if it goes over the 5 minutes, but make it as quick as possible”.
A request delayed by hosted-runner scheduling remains valid and can produce an approving review after five minutes.
Live revision, authorization, source coverage, scope, findings, draft and conflict checks remain enforced.
CI and native merge-queue acceptance remain separate requirements before merge.

The registry uses TargetSeconds instead of DeadlineSeconds.
Context records review_target for timing rather than approval expiry.
Preparation and model execution now share one protected runner job after credential-free admission.
This removes a runner allocation and the input artifact download between those stages.
The account concurrency lock covers preparation and review to preserve serial credential rotation.
The completion job still publishes failure reports and lifecycle reactions.

Pinned cached runtime images, medium reasoning and priority service remain configured.
The model retains a twenty-minute execution safety limit, independent of queue waiting.
The combined hosted job retains its fifty-minute platform timeout.
Image discovery and individual network operations retain their own bounded failure limits.
Free hosted runners cannot guarantee immediate startup or five-minute completion.

Process acceptance verifies that a review past its target can approve while material defects and revision checks remain blocking.
Remote workflow execution and live timing require deployment of the protected default-branch revision.

Local verification: 24 publisher process cases passed, including late approval and late blocking findings.
Steering passed for 18 affected Python files; scoped Pyright reported zero errors.
The workflow Zizmor scan found no new findings, and generated planning freshness passed.
