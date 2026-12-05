# Complete source assessment within existing review limits

The current complete-coverage requirement supersedes the earlier scoped five-point approval exception. Canonical policy and dependent review guidance now require complete actual source, policy and generated-input coverage at every score.

Adaptive review now supplements its initial diff excerpts with the existing immutable source reader. The prompt identifies every required source and mandatory policy, including policy text excluded by the unchanged 200 KB inline limit. Source pages remain limited to 65,536 bytes; the legacy 160,000-byte source limit, 36,000-byte adaptive excerpt allowance and configured 120-cent run limit are unchanged.

The runtime shares the existing two-attempt continuation path across review modes. A continuation retains the session, original execution deadline and verified remaining allowance. It does not retry transport failures or reserve a fresh budget. `ReviewCoverage/Missing.json` records unread ranges bound to the exact manifest and read-ledger digest.

Completion requires the independent gap-free source validator as well as immutable scope delivery validation. A five-point verdict without that proof cannot approve. Interrupted or incomplete assessments retain validated findings and an incomplete report; automation finalization does not manufacture review completion. Native publication distinguishes initial excerpt selection from complete required-source coverage. Continuations validate replacement reports before retaining them and preserve previously validated findings through malformed output and transport failure; per-attempt files remain separate.

Raw binary or compressed delivery remains unqualified for semantic artifact coverage. Base64 custody does not prove that the reviewer interpreted the artifact, and this repair supplies no artifact decoder or qualification waiver. Missing references, failed generated reconstruction, changed revisions, provider failure, exhausted allowance and every existing approval or merge gate retain their refusal behavior. Actual model completion within the unchanged allowance and protected container deployment remain unverified locally.

The `ReviewerSourceCompleteness20261205` register retains revision-bound evidence. Process coverage uses the real Git collector, restricted MCP reader, runtime turns and native publication preview with a local transport fixture; no model, CAD runtime or publication API is invoked. It covers 79 required sources, a policy-overflow case, a source larger than the legacy inline limit, same-session continuation, unread-source refusal, opaque compressed-artifact refusal and exhausted-budget refusal. Existing bundle, diagnostics and native publication compatibility checks remain applicable.

See the [operator guide](../../../Tasks/AccountReviewer.md) and [coverage gotcha](../../../Gotchas/Review/Runtime/Assessment/ScopedPacketsDoNotProveSourceCoverage.md).

The [malformed continuation gotcha](../../../Gotchas/Review/Runtime/Assessment/MalformedContinuationLosesFindings.md) records the independent P2 reproduction and process regression.

The transport entry also refuses any output destination that does not match the fixed attempt path, including under optimized Python. The malformed-report fixture uses a literal second-attempt destination rather than deriving a path from a repeated command-line read. See the [output-argument gotcha](../../../Gotchas/Review/Runtime/Assessment/RepeatedOutputArgumentNeedsGuard.md).

The shared execution deadline also covers source-validator startup. The synthetic timeout check preserves that deadline and distinguishes a controlled preflight timeout with zero model attempts from a launched child timeout. [Observed behavior](../../../Gotchas/Review/Runtime/Assessment/SourceStartupCanExhaustDeadline.md).
