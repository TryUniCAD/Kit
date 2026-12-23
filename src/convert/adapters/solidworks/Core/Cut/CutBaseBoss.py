from dataclasses import replace as Replace

from convert.adapters.solidworks.Core.Native import NativeModel, NativeOperation
from convert.adapters.solidworks.Resolved.Cut.CutProof import CutProof


# a complete two operation history proves the earlier selected body was created before its cut
def CutBaseBoss(Model: NativeModel, Proof: CutProof) -> NativeOperation | None:
    if len(Model.operations) != 2:
        return None
    BossValue, CutValue = Model.operations
    Source, Saved = Proof.Links.BossValue, Proof.Operation
    ProfileId = Proof.Links.Rectangle.FeatureId
    if (
        (
            BossValue.object_id,
            BossValue.name,
            BossValue.kind,
            BossValue.profile_id,
            BossValue.dependencies,
        ),
        (
            CutValue.object_id,
            CutValue.name,
            CutValue.kind,
            CutValue.profile_id,
            CutValue.dependencies,
        ),
    ) != (
        (Source["native_feature_id"], Source["name"], "join", ProfileId, (ProfileId,)),
        (
            Saved["native_feature_id"],
            Saved["name"],
            "cut",
            Proof.Links.CutProfile.FeatureId,
            (BossValue.object_id, Proof.Links.CutProfile.FeatureId),
        ),
    ):
        return None
    if not (
        BossValue.native_stream == CutValue.native_stream
        and BossValue.native_offset == Source["offset"]
        and BossValue.native_end <= CutValue.native_offset
        and BossValue.end_spec_offset == Source["end_specification"]["offset"]
        and Saved["parent_transfer_object"] == Source["transfer_object"]
        and Saved["transfer_object"] != Source["transfer_object"]
        and Saved["solid_body"]["body_id"] == Source["body_atom_id"]
        and Proof.Links.Cursor.Offset == len(Proof.Links.Cursor.BlobValue)
    ):
        return None
    return Replace(BossValue, creates_base_body=True)
