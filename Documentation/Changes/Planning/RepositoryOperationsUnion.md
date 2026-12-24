# Repository operations consolidation

This delivery combines normal pull request handoffs, project decoder status
synchronization, calibration refusal diagnostics and the removal of a vendor
decompilation listing. Source pull requests #525, #531, #556 and #563 retain
their individual histories and outstanding evidence.

The merge authorization change from #525 is not delivered here. As on main, only
a verified repository administrator can authorize an agent to merge. Changing that
rule needs its own pull request and an administrator's decision.

Project decoder observations remain retryable when GitHub is unavailable; decoding
does not qualify a feature. The deleted vendor listing remains in historical Git
objects and is not restored.

An independently reviewed subset of historical research records from #120 is
also imported with [source hashes and limitations](../../../re/solidworks/measurements/VerifiedDecodeEvidence/ImportProvenance.md).
The repository and contribution guidance now require license verification and
preservation of third-party attribution. The original source's naming cleanup
describes values already adopted by main; the maintained
[attribution change](../Policy/ProjectAttribution.md) records them.
Its proposed historical Fusion notice removals are deliberately not imported:
current contribution guidance requires resolving conflicting notices before
changing them. Existing notice bytes and copyright attribution remain intact.
This is an explicit retained-policy disposition, not a claim that those notices
were relicensed or their removal was verified.

The separate README progress consumer must be reconciled with the new project
categories before claiming consistent progress counts. Current-head CI, configured
review, project delivery-link transfer and merge-group acceptance remain open.

## Verification

The four pinned source heads are retained as ancestors. Planning sources were
reconciled and generated views rebuilt; further process and remote checks are
recorded in the delivery PR.
The initial Windows decoder status process timed out while reading captured output.
A later run unexpectedly entered native measurement; its owned launcher tree was
stopped. [The gotcha](../../Gotchas/Planning/DecoderStatusProcessPipeTimeout.md)
records the incident and the test fixture's unavailable-provider and fail-closed
case boundaries. At `356d6a90666d7b8bb53e6ef7b941d269bb5ef288`, the guarded
process passed in 67.93 seconds with the original 150 second deadline and recorded
an unavailable, unqualified native report. No native acceptance is claimed.

The security follow-up removes the fixture marker's environment-selected file write. Refusal is observed through captured stdout, and the isolated guard probe uses a process-owned temporary report. The registered status process also checks that a supplied marker destination remains absent. See the [marker path gotcha](../../Gotchas/Ci/Testing/Fixtures/EnvironmentMarkerPaths.md). Production runner behavior and all native-call guards remain unchanged; fresh hosted security verification is required.

## Delivery supersession

On 2026-12-15, source PRs 525, 531, 556 and 563 were closed unmerged as superseded by [PR #611](https://github.com/TryUniCAD/Kit/pull/611). Their exact tips were verified as ancestors of `f6f99c66bc8291de48357a80d6d3f77aaa79522f`, which passed all 86 PR checks. Each source retains its branch and an explicit replacement link. Existing task statuses, owners, historical evidence and unfinished exits are retained; closure does not complete their scope. The configured current-head review returned no reliable verdict or approval, and native merge-group acceptance remains outstanding. The replacement and its prerequisites are now covered by the user's explicit merge request, subject to all existing gates.
