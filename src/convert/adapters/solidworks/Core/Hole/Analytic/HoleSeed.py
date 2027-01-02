from convert.adapters.solidworks.Core.Hole.Analytic.SimpleHoleSpec import SimpleHoleSpec
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.VectorPlane import PlaneVector


# the seed must stay closed and anchored at its lower left corner when either span changes
def HoleSeed(Sizes: SimpleHoleSpec, WidthId: str, HeightId: str) -> Sketch:
    Corners = (
        PlaneVector(0.0, 0.0),
        PlaneVector(Sizes.Width, 0.0),
        PlaneVector(Sizes.Width, Sizes.Height),
        PlaneVector(0.0, Sizes.Height),
    )
    Edges = tuple(
        SketchEntity(
            f"seed:edge:{Index}",
            GeometryKind.KLine,
            LineGeometry(Start, Corners[(Index + 1) % 4]),
        )
        for Index, Start in enumerate(Corners)
    )
    Rules = [
        SketchRelation("seed:anchor", "fixed", (ConstraintRef(Edges[0].id, "start"),))
    ]
    for Index, Member in enumerate(Edges):
        AxisKind = "horizontal" if Index % 2 == 0 else "vertical"
        Rules.append(
            SketchRelation(f"{Member.id}:axis", AxisKind, (ConstraintRef(Member.id),))
        )
        Joint = (
            ConstraintRef(Edges[Index - 1].id, "end"),
            ConstraintRef(Member.id, "start"),
        )
        Rules.append(SketchRelation(f"{Member.id}:joint", "coincident", Joint))
    for Member, Measure, DriverId in (
        (Edges[0], "distance_x", WidthId),
        (Edges[1], "distance_y", HeightId),
    ):
        SpanRefs = (ConstraintRef(Member.id, "start"), ConstraintRef(Member.id, "end"))
        Rules.append(SketchRelation(f"{Member.id}:span", Measure, SpanRefs, DriverId))
    return Sketch(
        "seed:profile",
        "SeedProfile",
        "seed:plane",
        Edges,
        tuple(Rules),
        (WidthId, HeightId),
        (tuple(Member.id for Member in Edges),),
    )
