from dataclasses import replace as ReplaceValue
from io import BytesIO
from typing import cast as CastValue

from pytest import approx as Approx, mark as MarkTests, raises as ExpectError

from convert import write_document as WriteDocument
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Core.SolidworksLocalBodyTests import ShellMeasures
from tests.Convert.Solidworks.PartConversion.BlockSolids.AssertBlock import ReadBlock
from tests.Convert.Solidworks.PartConversion.PrismSurface.MakePrismInput import (
    MakePrismInput,
)


# native measurements and directed face loops independently constrain the area retained through the typed document boundary
@MarkTests.parametrize(
    ("RoleName", "Quick"),
    (
        ("Skew", False),
        ("Step", False),
        ("Skew", True),
        ("Step", True),
        ("BaselineReconstruction", True),
        ("BaselineEdited", True),
        ("HeldOutReconstruction", True),
        ("HeldOutEdited", True),
    ),
)
def TestPrismArea(RoleName: str, Quick: bool) -> None:
    Payload, Options, Initial = MakePrismInput(RoleName, Quick)
    Document = CadDocument.from_json(ReadBlock(Payload).to_json())
    Model = Document.brep
    assert Model is not None and not Document.brep_payloads
    (Solid,) = Document.bodies
    assert Model.validate(frozenset((Solid.id,))) == ()
    assert len(Model.bodies) == 1 and Model.bodies[0].design_body_id == Solid.id
    assert len(Model.shells) == 1 and Model.shells[0].closed
    assert all(Surface.same_sense for Surface in Model.faces)
    assert not any(Usage.reversed for Usage in Model.shell_uses)
    assert not any(Usage.reversed for Usage in Model.face_uses)
    Volume, AreaValue, Center = ShellMeasures(Model)
    assert AreaValue == Approx(CastValue(float, Initial["area_m2"]) * 1e6, rel=1e-10)
    assert Volume == Approx(CastValue(float, Initial["volume_m3"]) * 1e9, rel=1e-10)
    Actual = CastValue(list[float], Initial["centre_of_mass_m"])
    assert Center == Approx(tuple(Coord * 1000 for Coord in Actual), abs=1e-9)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
    assert Solid.topology.volume == Approx(Volume, rel=1e-10)
    assert Solid.topology.surface_area == Approx(AreaValue, rel=1e-10)
    assert Solid.topology.valid is None
    Bounds = Solid.topology.bounding_box
    assert Bounds is not None
    assert Bounds.minimum.z == 0.0
    assert Bounds.maximum.z == Approx(
        CastValue(float, Initial["depth_m"]) * 1000, abs=1e-9
    )
    Output = BytesIO()
    Result = WriteDocument(
        Document,
        Output,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        values=Options.values,
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    assert Output.getvalue() == Payload


# an exact native receipt cannot authorize a stale surface measurement even when the profile and volume agree
def TestStaleArea() -> None:
    Payload, Options, _ = MakePrismInput("Step", True)
    Document = ReadBlock(Payload)
    (Solid,) = Document.bodies
    Summary = Solid.topology
    assert Summary.surface_area is not None
    Changed = ReplaceValue(Summary, surface_area=Summary.surface_area + 1.0)
    Stale = ReplaceValue(Document, bodies=(ReplaceValue(Solid, topology=Changed),))
    Output = BytesIO(b"untouched")
    with ExpectError(ValueError, match="cold readback differs"):
        _ = WriteDocument(
            Stale, Output, destination_format="solidworks.sldprt", values=Options.values
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0
