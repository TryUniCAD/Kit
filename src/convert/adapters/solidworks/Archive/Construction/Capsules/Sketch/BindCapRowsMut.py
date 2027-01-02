from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.CapsuleGraph import (
    CapsuleGraph,
)


# each array advances its own creation counter while both segment kinds advance the common permanence and geometry stamps
def BindCapRowsMut(Graph: CapsuleGraph) -> None:
    Points = Graph.PointValues
    Lines = Graph.LineValues
    ArcsValue = Graph.ArcValues
    NextMarker = len(Lines) + len(ArcsValue) + 1
    Graph.SketchValue.FieldsValue.update(
        points=tuple({"kind": 0, "point": Point.FieldsValue} for Point in Points),
        lines=tuple({"flags": 0, "line": Entry.FieldsValue} for Entry in Lines),
        arcs=tuple({"flags": 0, "arc": Entry.FieldsValue} for Entry in ArcsValue),
        npoints=len(Points),
        nlines=len(Lines),
        narcs=len(ArcsValue),
        f130=NextMarker,
        f56c=NextMarker,
    )
    Creation = CastValue(dict[str, int], Graph.SketchValue.FieldsValue["f140"])
    Creation.update(f08=len(Points) + 1, f0c=len(Lines) + 1, f10=len(ArcsValue) + 1)
