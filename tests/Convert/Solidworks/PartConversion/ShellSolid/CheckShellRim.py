from pytest import approx as Approx

from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Features.FeatureBody import DesignBody
from tests.Convert.Solidworks.Core.SolidworksLocalBodyTests import (
    RingMeasures,
    RingPoints,
)
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import ShellCase
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutShape import (
    CheckBodyShape,
)


# the removed top cap must leave a clockwise opening on the rim and five inward cavity faces
def CheckShellRim(Model: BrepModel, Solid: DesignBody, Request: ShellCase) -> float:
    assert Model.validate(frozenset((Solid.id,))) == ()
    Faces = CheckBodyShape(Model, Solid, (11, 24, 16))
    assert len(Model.loops) == 12 and len(Model.face_uses) == 11
    assert not any(Usage.reversed for Usage in Model.face_uses)
    assert sum(not Entry.same_sense for Entry in Faces) == 5
    (RimFace,) = (Entry for Entry in Faces if len(Entry.loop_ids) == 2)
    (Opening,) = (Entry for Entry in Model.loops if not Entry.outer)
    assert RimFace.same_sense and Opening.id in RimFace.loop_ids
    EdgeUses = {Entry.id: Entry for Entry in Model.coedges}
    assert len(Opening.coedge_ids) == 4
    assert all(EdgeUses[UseId].reversed for UseId in Opening.coedge_ids)
    for EdgeValue in Model.edges:
        assert sorted(
            Usage.reversed for Usage in Model.coedges if Usage.edge_id == EdgeValue.id
        ) == [False, True]
    Points = RingPoints(Model, Opening)
    LeftEdge, Bottom, Right, Upper = Request.CornersValue
    Inset = Request.WallValue
    assert all(Point.z == Approx(Request.DepthValue) for Point in Points)
    assert sorted(Point.x for Point in Points) == Approx(
        [LeftEdge + Inset] * 2 + [Right - Inset] * 2
    )
    assert sorted(Point.y for Point in Points) == Approx(
        [Bottom + Inset] * 2 + [Upper - Inset] * 2
    )
    return RingMeasures(Points)[1]
