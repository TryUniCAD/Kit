from convert.adapters.Fusion.Native.Rectangle.CurveTags import CurveTag
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.Formats.Fusion.BrepCodec.Journal.Planar.CheckLineEdge import CheckLineEdge
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.Topology.AsmEdge.AsmPoints import ReadAsmPoints
from convert.Formats.Fusion.Topology.AsmEdge.AsmPrism import ReadAsmBody, ReadAsmPrism
from convert.Formats.Fusion.Topology.AsmEdge.AsmPrismEdges import ReadAsmEdges
from convert.Formats.Fusion.Topology.AsmEdge.AsmTable import AsmTable
from convert.Formats.Fusion.Topology.AsmEdge.PrismCarriers import CheckPrismPlane
from convert.Formats.Fusion.Topology.AsmEdge.PrismSource import JoinPrismEdges
from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel


# offset names must join all generated face and edge incidence while retained line carrier intervals contain their current endpoints
def CheckOffsetName(
    Records: AsmTable,
    Table: LiveTable,
    Handle: int,
    Geometry: BrepModel,
    Shape: RectGeometry,
) -> int:
    TagMap = tuple(CurveTag(Value) for Value in Shape.LineNodes)
    BodyId = ReadAsmBody(Records, Handle, frozenset((Handle,)))
    Prism = ReadAsmPrism(Records, BodyId, len(TagMap), AllowIdentity=True)
    Edges = ReadAsmEdges(Records, Prism, len(TagMap))
    Points = ReadAsmPoints(Records, Edges, len(TagMap))
    _, _, Faces = JoinPrismEdges(Geometry, Prism, Edges, Points, TagMap)
    for Value in Edges.values():
        Slots = tuple(
            Index for Index in Table.LiveSlots if Table.Records[Index] == Value.Identity
        )
        if len(Slots) != 1:
            raise ValueError(
                "Offset named edge has no unique live typed journal record"
            )
        CheckLineEdge(Table, Slots[0])
    Surfaces = {Value.id: Value for Value in Geometry.surfaces}
    for Identity, FaceValue in Faces.items():
        Surface = Surfaces[FaceValue.surface_id]
        if not isinstance(Surface, PlaneSurface):
            raise ValueError("Offset expected face is not planar")
        CheckPrismPlane(Records, Identity, Surface)
    return BodyId
