# Project naming cleanup

Kit uses the current `TryUniCAD/Kit` repository links. The JSON adapter advertises `application/vnd.unicad.kit+json`. FreeCAD document creator and comment properties identify Kit. These values follow the naming already adopted on main.

Historical research paths omit the retired parent directory name. These normalized paths identify research locations and may differ from current filesystem locations. The pinned standards source, source hashes and inventory remain available through the [standards index](../../../.agents/skills/standard-pr-practice/references/Standards/Index.md). See the [normalization gotcha](../../Gotchas/Policy/HistoricalNamingNormalization.md).

The conflict repair kept the current main versions of the overlapping naming and policy changes. It retained the [verified decode records](../Solidworks/VerifiedDecodeEvidence.md) and [licensing documentation corrections](LicensingAccuracy.md) from this branch. Git confirmed that the decode record files were unchanged by the merge and that the staged patch passed `git diff --check`.
