from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.BindCapEndsMut import (
    BindCapEndsMut,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.CapsuleGraph import (
    CapsuleGraph,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# first use determines point creation order and centre visits contribute to counts without adding endpoint handles
def WireCapsuleMut(Graph: CapsuleGraph) -> None:
    Roles: list[ArchiveNode] = []
    Centers: list[ArchiveNode] = []
    for Marker, Segment in enumerate((*Graph.LineValues, *Graph.ArcValues), start=1):
        Fields = Segment.FieldsValue
        IsCurve = Segment in Graph.ArcValues
        Members = Graph.ArcValues if IsCurve else Graph.LineValues
        Index = Members.index(Segment)
        Fields.update(f08=Marker, f0c=Index + 1)
        Roles.extend(BindCapEndsMut(Graph, Segment, Index))
        if IsCurve:
            Center = ArchiveNode.RequireNode(Fields["_center"])
            Centers.append(Center)
            Roles.append(Center)
    Creation = tuple(dict.fromkeys(Roles))
    for Point in Graph.PointValues:
        Point.FieldsValue.update(
            f0c=Creation.index(Point) + 1,
            fe8=Roles.count(Point),
            fec=Centers.count(Point),
        )
