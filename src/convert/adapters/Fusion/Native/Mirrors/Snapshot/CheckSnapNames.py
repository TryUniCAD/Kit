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


# both cached source solids retain complete cap side and seed operation identities without unmodeled names
def CheckSnapNames(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Proof: MirrorProof,
    Shape: RectGeometry,
    Table: LiveTable,
) -> None:
    TagMap = ReadFeatureTags(Table)
    if TagMap.pop(1, None) != FeatureTag(Proof.RecipeName, (), 7, 0):
        raise ValueError("Mirror pattern snapshot source names another seed operation")
    _, _, Sides = ReadProgenitors(Graph, Context, Shape)
    Faces: set[int] = set()
    for RootRef in (1, 2):
        Shell = ReadPlacedBody(Table, RootRef)
        Values = {
            SlotRef: TagMap[SlotRef] for SlotRef in Shell.FaceRefs if SlotRef in TagMap
        }
        _ = CheckFaceTags(
            Shell,
            Values,
            int(Proof.RecipeName),
            NumberValue(Context.Along.Fields["value"]),
            Sides,
            SelectedCurves(Shape),
        )
        Faces.update(Shell.FaceRefs)
    if Faces != set(TagMap):
        raise ValueError("Mirror snapshot has unowned extra feature names")
