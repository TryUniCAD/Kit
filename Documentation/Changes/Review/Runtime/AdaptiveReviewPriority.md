# Prioritize important review changes

Adaptive review ranks security boundaries and executable source before evidence, ordinary documentation and generated views.
Renamed paths retain security priority from their previous name.
The selector allocates up to half the diff allowance to each important file instead of dividing space across every changed path.
Small source changes therefore remain complete while large files receive larger coherent excerpts.
Diff context uses three lines instead of five.
Complete planning snapshots replace duplicate excerpts only when those snapshots were successfully collected.

The review prompt prioritizes changed contracts and failure paths, reuses shared facts, and targets concise output.
The existing prompt fit, output reserve, spending guard and independent approval gates remain enabled.
No fixed budget can guarantee provider completion or approval for arbitrary changes.
Unavailable material and incomplete excerpts remain explicit in published scope.

## Verification

The existing scoped collector process fixture now mixes security code, ordinary source and large documentation.
It checks security priority, complete small source, code ordering before documentation and the encoded scope bound.
The shared merge-queue suite executes this fixture; local execution was not requested.
Hosted cost, semantic quality and queue acceptance remain pending.

CI at `e3b81f88d6fe36391ac18445df1eab02a43f5f59` rejected the expanded fixture's incorrect complete-input claim.
The fixture now declares its truncated documentation and verifies that a forged complete-input claim is rejected.
The trusted coverage validator remains unchanged.
[Failed process run](https://github.com/TryUniCAD/Kit/actions/runs/47086031220/job/144182366901).

Review run `47086091425` failed publication because its selected head or live base changed.
The revision guard remained effective; the failure did not establish a model-budget failure.
Current main was integrated and planning outputs regenerated to resolve generated-file conflicts.
[Fork mention admission](../../../Gotchas/Review/Admission/ForkMentionsAreIgnored.md) explains the separate missing acknowledgement on PR #449.
