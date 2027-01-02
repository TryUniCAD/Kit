from json import loads as LoadJson

from pytest import approx as Approx, mark as MarkTests

from interchange.brep.Curves.BrepCurves import CircleCurve
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PartConversion.BlockSolids.AssertBlock import ReadBlock
from tests.Convert.Solidworks.RevolveSolids.AssertRevAxis import AssertRevAxis
from tests.Convert.Solidworks.RevolveSolids.MakeRevPayload import MakeRevPayload
from tests.Convert.Solidworks.SharedRevolve.ReadRevCase import (
    KRevolvePins,
    KRevolveProof,
)


# the swept rectangle leaves two cylindrical walls and four planar faces even without a saved kernel body
def AssertRevBody(Document: CadDocument) -> None:
    Model = Document.brep
    assert Model is not None and not Document.brep_payloads
    (Solid,) = Document.bodies
    Summary = Solid.topology
    assert len(Model.bodies) == 1 and Model.bodies[0].design_body_id == Solid.id
    assert len(Model.regions) == 1 and Model.regions[0].solid
    assert len(Model.shells) == 1 and Model.shells[0].closed
    assert Summary.valid and Summary.solid_count == Summary.shell_count == 1
    assert Summary.face_count == len(Model.faces) == len(Model.loops) == 6
    assert Summary.edge_count == len(Model.edges) == 12
    assert Summary.vertex_count == len(Model.vertices) == 8
    assert sum(isinstance(Value, CylinderSurface) for Value in Model.surfaces) == 2
    assert sum(isinstance(Value, PlaneSurface) for Value in Model.surfaces) == 4
    assert sum(isinstance(Value, CircleCurve) for Value in Model.curves) == 4


# the measured world centroid detects reversed sweeps that preserve both volume and area
@MarkTests.parametrize("Plane", ("Right", "Top"))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestRevSolid(Plane: str, Quick: bool) -> None:
    Source, Payload = MakeRevPayload(Plane, Quick)
    Document = ReadBlock(Payload)
    NativePath = KRevolveProof / "SdkPrincipalRevolveMacNative01.json"
    Report = LoadJson(NativePath.read_bytes())
    assert Report["controls_healthy"] is True
    (Entry,) = (
        Record
        for Record in Report["cases"].values()
        if Record["generated_sha256"] == KRevolvePins[Plane]
    )
    Measured = Entry["phases"]["open"]
    assert Measured["body_count"] == 1
    AssertRevAxis(Document, Source, Measured["angle_radians"])
    AssertRevBody(Document)
    (Solid,) = Document.bodies
    Measures = Measured["mass"]
    Center = tuple(Value * 1000 for Value in Measures["com"])
    assert Solid.topology.volume == Approx(Measures["volume"] * 1e9, rel=1e-10)
    assert Solid.topology.surface_area == Approx(Measures["area"] * 1e6, rel=1e-10)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
