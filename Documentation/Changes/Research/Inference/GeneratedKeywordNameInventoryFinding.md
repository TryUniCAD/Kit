# Generated keyword name inventory finding

## Behavior

This documentation records why a reader-only `Exploded Views 19` label appears in an accepted SOLIDWORKS capture replay.
The source keyword name is empty. The reader generates the label from the keyword type and object id.
A bounded research probe records separate native feature, UI tree, and part exploded-view inventories.
No production decoder, catalogue capture, or qualification behavior changes.

## Use and limitations

Use the [finding](../../../../re/solidworks/CatalogueEvidence/GeneratedKeywordName.md) to identify the bound artifacts and unresolved inventory question.
The [reader gotcha](../../../Gotchas/Conversion/Solidworks/Readers/GeneratedKeywordNamesDifferFromNativeNames.md) explains how to interpret generated labels.
The bounded native observation reproduces the original unique feature inventory.
It does not justify deleting source metadata or qualifying the reader.
The probe uses existing owned-session helpers and opens a verified source copy read-only.
It retains that document open and force-stops only the instance whose process identity it owns.
The receipt distinguishes forced termination from normal application shutdown.
Its output is research evidence and does not qualify a controller capture.
The parent task owns native execution. Its first attempt failed before opening the source, and its typed retry succeeded.
The [COM discovery gotcha](../../../Gotchas/Conversion/Solidworks/Readers/PowerShellComTypeDiscoveryCanFail.md) records that failure and the typed-interface repair.

## Verification

Inspected the accepted replay and its native report on 2026-12-04.
Verified the bundle and source SHA-256 values before an offline strict public-reader inspection with Python 3.14.6.
The reader returned 26 timeline nodes. The bound native observation contains 25 nodes.
The unmatched label belongs to keyword object 19, whose retained `Name` attribute is empty.
PowerShell parser validation and dependency compilation passed without starting a native application.
The first parent-run probe recorded successful owned-process cleanup and an unchanged source hash after the COM discovery failure.
The repaired typed probe compiled against the exact registered build and completed with exit code zero in the parent-owned session.
It recorded 26 feature occurrences, including a repeated absorbed sketch, and 25 unique name/type pairs matching the original capture.
Both UI panes contained 11 nodes. Neither contained the generated label.
The only configuration reported zero exploded views and an empty name list.
The source hash remained unchanged, and forced owned cleanup and observed exit both passed.
Both exact receipts remain beside the finding. No production acceptance is claimed.
Review then narrowed two broad exception catches to expected failures without changing native reads or process ownership.
The final helper compiled successfully. The native receipt remains bound to its original measured helper hash.
No later native run is claimed for this exception-only repair.
No output acceptance was claimed, and no tests were run.
