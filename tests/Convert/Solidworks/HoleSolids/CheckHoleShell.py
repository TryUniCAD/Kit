from math import tau as FullTurn

from pytest import approx as Approx

from convert.api.PreviewHole import SimpleHoleSpec
from interchange.brep.Curves.BrepCurves import CircleCurve
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutShape import (
    CheckBodyShape,
)


# each circular boundary needs a full turn shared by two faces traversing the same edge in opposite senses
def CheckHoleRims(Shape: BrepModel, Sizes: SimpleHoleSpec) -> tuple[str, str]:
    Circles = {
        Curve.id: Curve for Curve in Shape.curves if isinstance(Curve, CircleCurve)
    }
    assert len(Circles) == 2
    Levels: dict[str, float] = {}
    for Segment in Shape.edges:
        assert sorted(
            Usage.reversed for Usage in Shape.coedges if Usage.edge_id == Segment.id
        ) == [False, True]
        if Segment.curve_id in Circles:
            Curve = Circles[Segment.curve_id]
            assert (Curve.center.x, Curve.center.y, Curve.radius) == Approx(
                (Sizes.CenterX, Sizes.CenterY, Sizes.Diameter / 2.0), abs=1e-10
            )
            assert abs(Curve.axis.z) == 1
            assert Segment.start_vertex_id == Segment.end_vertex_id
            assert Segment.end_parameter - Segment.start_parameter == Approx(
                FullTurn, abs=1e-10
            )
            Levels[Segment.id] = Curve.center.z
    Lower, Upper = sorted(Levels, key=Levels.__getitem__)
    Floor = 0.0 if Sizes.BlindDepth is None else Sizes.Thickness - Sizes.BlindDepth
    assert (Levels[Lower], Levels[Upper]) == Approx((Floor, Sizes.Thickness), abs=1e-10)
    return Lower, Upper


# the subtractive wall must join both circular rims inside a single closed solid
def CheckHoleShell(Document: CadDocument, Sizes: SimpleHoleSpec) -> None:
    (Solid,) = Document.bodies
    Shape = Document.brep
    assert Shape is not None and Shape.validate(frozenset((Solid.id,))) == ()
    assert len(Shape.bodies) == len(Shape.regions) == len(Shape.shells) == 1
    Through = Sizes.BlindDepth is None
    Counts = (7 if Through else 8, 14, 10)
    Faces = CheckBodyShape(Shape, Solid, Counts)
    assert len(Faces) == len(Shape.faces)
    assert len(Shape.loops) == 10 and len(Shape.coedges) == 28
    LowerRim, UpperRim = CheckHoleRims(Shape, Sizes)
    (Cylinder,) = (
        Surface for Surface in Shape.surfaces if isinstance(Surface, CylinderSurface)
    )
    assert abs(Cylinder.axis.z) == 1
    assert (Cylinder.origin.x, Cylinder.origin.y, Cylinder.radius) == Approx(
        (Sizes.CenterX, Sizes.CenterY, Sizes.Diameter / 2.0), abs=1e-10
    )
    (Cavity,) = (Panel for Panel in Faces if Panel.surface_id == Cylinder.id)
    assert not Cavity.same_sense
    Segments = {Usage.id: Usage.edge_id for Usage in Shape.coedges}
    Rings = {
        Entry.id: Segments[Entry.coedge_ids[0]]
        for Entry in Shape.loops
        if len(Entry.coedge_ids) == 1
    }
    assert {Rings[Index] for Index in Cavity.loop_ids} == {LowerRim, UpperRim}
    CheckHoleCaps(Shape, Sizes, Rings, LowerRim, UpperRim)


# only a through hole opens the lower cap while a blind hole must retain an upward facing floor
def CheckHoleCaps(
    Shape: BrepModel,
    Sizes: SimpleHoleSpec,
    Rings: dict[str, str],
    LowerRim: str,
    UpperRim: str,
) -> None:
    Through = Sizes.BlindDepth is None
    Loops = {Entry.id: Entry for Entry in Shape.loops}
    Planes = {
        Surface.id: Surface
        for Surface in Shape.surfaces
        if isinstance(Surface, PlaneSurface)
    }
    assert len(Planes) == len(Shape.faces) - 1
    CapFaces = {
        Planes[Panel.surface_id].origin.z: Panel
        for Panel in Shape.faces
        if Panel.surface_id in Planes and abs(Planes[Panel.surface_id].normal.z) == 1
    }
    Bottom, *Floors, Upper = (CapFaces[Level] for Level in sorted(CapFaces))
    assert (min(CapFaces), max(CapFaces)) == Approx((0.0, Sizes.Thickness), abs=1e-10)
    for Panel in CapFaces.values():
        Normal = Planes[Panel.surface_id].normal.z * (1 if Panel.same_sense else -1)
        assert Normal == (-1 if Panel == Bottom else 1)
    for Panel, RimId in ((Upper, UpperRim), (Bottom, LowerRim if Through else None)):
        (Perimeter,) = (Loops[Index] for Index in Panel.loop_ids if Loops[Index].outer)
        assert len(Perimeter.coedge_ids) == 4
        Holes = [Rings[Index] for Index in Panel.loop_ids if not Loops[Index].outer]
        assert Holes == ([] if RimId is None else [RimId])
    if Sizes.BlindDepth is None:
        assert not Floors
    else:
        (Floor,) = Floors
        assert Planes[Floor.surface_id].origin.z == Approx(
            Sizes.Thickness - Sizes.BlindDepth, abs=1e-10
        )
        (FloorId,) = Floor.loop_ids
        assert Loops[FloorId].outer and Rings[FloorId] == LowerRim
