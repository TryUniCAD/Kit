from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import (
    ReadFeatureTags,
    CheckFaceTags,
    SelectedCurves,
)
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedOwners import ReadProgenitors
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag


# source and reflected faces must preserve each named cap and side with the exact operation lineage
def CheckMirrTags(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Proof: MirrorProof,
    Shape: RectGeometry,
    Table: LiveTable,
    Handles: tuple[int, int],
    Operations: tuple[int, int],
) -> None:
    TagMap = ReadFeatureTags(Table)
    Shells = {
        Value.Prefix.EntityTag: ReadPlacedBody(Table, Index)
        for Index in Table.LiveSlots
        if isinstance(Value := Table.Entities[Index], BodyNode)
    }
    Original = Shells[Handles[0]]
    Reflected = Shells[Handles[1]]
    if TagMap.pop(Original.BodyRef, None) != FeatureTag(
        Proof.RecipeName, (), 7, 0
    ) or TagMap.pop(Reflected.BodyRef, None) != FeatureTag(
        str(Operations[0]), (), 1, 0
    ):
        raise ValueError(
            "Mirror body tags identify another original or reflected operation"
        )
    _, _, Sides = ReadProgenitors(Graph, Context, Shape)
    SourceTags = {
        SlotRef: TagMap[SlotRef] for SlotRef in Original.FaceRefs if SlotRef in TagMap
    }
    SourceFaces = CheckFaceTags(
        Original,
        SourceTags,
        int(Proof.RecipeName),
        NumberValue(Context.Along.Fields["value"]),
        Sides,
        SelectedCurves(Shape),
    )
    CopyFaces = {}
    for SlotRef, RingValue in zip(Reflected.FaceRefs, Reflected.Rings, strict=True):
        TagValue = TagMap.get(SlotRef)
        if (
            TagValue is None
            or TagValue
            != FeatureTag(
                TagValue.PrimaryId, (int(Proof.RecipeName), *Operations), 0, 0
            )
            or TagValue.PrimaryId in CopyFaces
        ):
            raise ValueError("Mirror reflected face operation lineage is incomplete")
        CopyFaces[TagValue.PrimaryId] = frozenset(
            Reflected.PointsCm[Index] for Index in RingValue
        )
    Expected = {
        FaceName: frozenset((-Point[0], Point[1], Point[2]) for Point in Points)
        for FaceName, Points in SourceFaces.items()
    }
    if CopyFaces != Expected or set(TagMap) != {
        *Original.FaceRefs,
        *Reflected.FaceRefs,
    }:
        raise ValueError(
            "Mirror reflected face names do not own reflected source geometry"
        )
