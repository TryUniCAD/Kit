# Duplicated task registers exceed the source limit

## Expectation

Adding an explicit campaign claim should preserve complete planning-input review.

## Actual behavior

The CAD handoff copied the entire canonical campaign register into `Links.json`.
The file grew to 255,338 bytes, above the source reader's fixed 160,000-byte limit.
The production context omitted that input and could not qualify generated reconstruction.
Removing the campaign duplication alone still left 187,439 bytes because historical task metadata also accumulated there.

## Workaround

Keep canonical claim fields in `Links.json` and link the full owning register.
Retain supplemental history under stable task IDs in a linked details record.
Verify that merging the details back restores every original task value.
Preserve scope links, dependencies, schedules and acceptance requirements.
Regenerate with the unchanged trusted generator and compare before and after bytes.
Run the process compatibility check after committing the corrected baseline.
Keep the source limit, review budgets and complete-input assertions unchanged.

See the [change entry](../../../Changes/Planning/CanonicalTaskClaimInputs.md) and its appended reconstruction and preservation receipts.

PR #468 encountered the same limit after integrating PR #491: the combined `Links.json` reached 160,024 bytes.
The reviewer budget process omitted that input before applying its synthetic pressure.
Move accumulated historical blocker text to its existing owning source, retain the exact previous value there, and keep unresolved requirements in the canonical task.
The [preserved CodeQL task history](../../../Changes/Ci/DecodingPrCodeql.md#planning-history-preservation) records this correction.
