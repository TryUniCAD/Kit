# The ACT audit roster omits offset and mirror edits

## Expectation

The [ACT audit](../../../../../../re/CadCampaign20261204/FusionActTail/InputScope.json) already includes both edited blind holes, so a successful run can appear to cover the edited offset and mirror as well.

## Observation

The historical audits use fixed input lists and reader pins. The offset and mirror edits belong to a separate [seed roster](../../../../../../re/CadCampaign20261204/FusionSeedSemantics/InputScope.json).
Changing the old rosters would invalidate the earlier comparison.

## Procedure

Keep the reference runs unchanged. Pin the seven seed archives and reader revision separately, then apply `audit`, `test_hypotheses` and `resolve_owner` to the corresponding baselines and edits.
Check the entire indexed stream after re-emission. Record the typed end, total extent and digest of any remaining bytes.
The [four edited saves](../../../../../../re/CadMirrorStrict20261205/Evidence/EditedAct/Report.json) each retained two bytes. A shorter name predicts the length in these examples but cannot explain the byte values.
