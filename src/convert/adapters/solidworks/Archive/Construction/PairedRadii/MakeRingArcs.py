from math import isclose as IsClose
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Circles.CircleGraph import (
    CircleGraph,
)
from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeArcHandle import (
    MakeArcHandle,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeCircle import (
    MakeCircle,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeCircleArc import (
    MakeCircleArc,
)
from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import (
    ReadRows,
    RequireRecord,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.MakeRingPoint import (
    MakeRingPoint,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# distinct radii can collapse onto the same seam after translation to a distant centre
def CheckRings(Outer: CircleInput, Inner: CircleInput) -> None:
    if any(
        type(CastValue(object, Member)) is not CircleInput for Member in (Outer, Inner)
    ):
        raise TypeError("paired radii require two validated circles")
    if (
        Outer.CenterValue != Inner.CenterValue
        or not 0.0 < Inner.RadiusValue < Outer.RadiusValue
    ):
        raise ValueError("paired circles require one centre and strictly nested radii")
    if not Outer.CenterValue[0] < Inner.MarkerValue[0] < Outer.MarkerValue[0]:
        raise ValueError("paired circles require distinct representable seams")
    for Circle in (Outer, Inner):
        if not IsClose(
            Circle.MarkerValue[0] - Circle.CenterValue[0],
            Circle.RadiusValue,
            rel_tol=1e-14,
            abs_tol=0.0,
        ):
            raise ValueError(
                "circle seam displacement must represent its driving radius"
            )


# the inner arc reuses the actual centre but needs its own seam and local adjacency handle
def MakeRingArcs(
    Outer: CircleInput, Inner: CircleInput, ProfileValue: ArchiveNode
) -> tuple[CircleGraph, CircleGraph]:
    CheckRings(Outer, Inner)
    First = MakeCircle(Outer, ProfileValue)
    Sketch = First.SketchValue
    Center = First.CenterValue
    Fields = Sketch.FieldsValue
    Points = ReadRows(Fields["points"])
    Curves = ReadRows(Fields["arcs"])
    Marker = MakeRingPoint(Sketch, Inner.MarkerValue, len(Points))
    Curve = MakeCircleArc(Sketch, Center, Marker, 0, len(Points), len(Curves))
    Marker.FieldsValue.update(
        fe4=2, fe8=2, h1=MakeArcHandle(Sketch, Curve, len(Curves))
    )
    Points = (*Points, {"kind": 0, "point": Marker.FieldsValue})
    Curves = (*Curves, {"flags": 0, "arc": Curve.FieldsValue})
    Center.FieldsValue.update(fe8=len(Curves), fec=len(Curves))
    Fields.update(
        points=Points,
        arcs=Curves,
        npoints=len(Points),
        narcs=len(Curves),
        f130=len(Curves) + 1,
        f56c=len(Curves) + 1,
        f140={
            **RequireRecord(Fields["f140"]),
            "f08": len(Points) + 1,
            "f10": len(Curves) + 1,
        },
    )
    return First, CircleGraph(Sketch, Curve, Center, Marker, Inner.RadiusValue)
