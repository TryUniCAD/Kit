# Match review effort to risk

The [trusted registry](../../../../.agents/skills/standard-pr-practice/ReviewBot.json) keeps
`gpt-6.1-terra` on the default service tier. Adaptive reviews use `ReasoningEffort`
(`low`) for ordinary changes and `HighRiskReasoningEffort` (`medium`) for sensitive changes.
The same rules apply to new PRs and explicit reassessments.

The [collector](../../../../.github/scripts/Review/Bundle/Scoped/ScopeDiff.cjs) checks both names of a rename.
Workflow, action, automation script, migration and access control paths can trigger medium reasoning.
This includes reviewer prompts, files under `.github/config/` and the root `pyproject.toml`.
These files can change how a scanner runs or which dependency version it loads.
Changes to authorization or credential handling in selected source lines can also trigger it.
Ordinary prose and the PR description do not raise effort. These signals can miss unfamiliar
names or code outside the selected excerpts. The verification table records the actual setting and truncation count.

At current settings, source and workflow changes can use up to 120,000 encoded diff bytes.
Ordinary text uses at most 36,000 of those bytes. The collector reserves up to 2,048 bytes
for each subsequent source file while room remains. It uses leftover space to complete
earlier source excerpts before adding ordinary text. Large files can still be partial.
Each excerpt names its file once. The collector removes repeated path headers before
the first hunk, preserving mode information, hunk locations, content and rename headers.
The [nested patch check](../../../Gotchas/Review/Context/NestedPatchLines.md) preserves
added or removed lines whose content begins with another diff marker.
The prompt shares unchanged planning text when that saves space. The manifest retains
both original snapshots and preflight still counts their full size.

The reviewer checks callers, validation, side effects, failures and relevant tests in the supplied material.
It makes one attempt with the existing ten-minute execution limit, $1.20 per run and $100 shared daily cap.
See the [review guide](../../../Tasks/AccountReviewer.md#adaptive-diff-review) for coverage limits.

## Verification

The [archived PR 765 replay](../../../Gotchas/Review/Context/FixedDiffLimit.md) included all 39 code, workflow and test diffs.
The [process scenarios](../../../../tests/Policy/ReviewBundle/ScopedEvidence.cjs) checked low and medium through the runtime with a simulated client.
The [planning scenario](../../../../tests/Policy/ReviewBundle/PlanningInputProcess.cjs) recovered both snapshots exactly and checked the uncompressed fallback.
The [pinned client](../../../../tests/Policy/ReviewBundle/ScopedClient.cjs) sent the expected model and effort to a loopback server with fake credentials.
At both levels a failed TLS handshake, an HTTP 503 and a successful report each used one connection.
These checks do not measure live token consumption or defect detection. The protected workflow uses the default branch.
