from io import BytesIO
from math import pi as PiValue

from pytest import approx as Approx, mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.SweepFeature import SweepFeature
from tests.Convert.Solidworks.PartConversion.SweepSolid.AssertSweep import (
    AssertSweep,
    CheckSweepMass,
)
from tests.Convert.Solidworks.PartConversion.SweepSolid.MakeSweepInput import (
    MakeSweepInput,
)
from tests.Convert.Solidworks.SweepWriting.MakeSweepDoc import (
    KMeasuredSweeps,
    KSweepCases,
)


# requesting a solid must preserve the two live sketches and the density owned by the swept body
def ReadSweep(Payload: bytes, Index: int) -> CadDocument:
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Design = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=False
    )
    assert Design.brep is None and not Design.brep_payloads
    (Stock,) = Design.bodies
    assert Stock.topology.volume is None and Stock.topology.surface_area is None
    assert "solidworks.body_centroid_mm" not in Stock.attributes
    assert "solidworks.body_mass_kg" not in Stock.attributes
    assert (
        Design.parameters == Document.parameters
        and Design.sketches == Document.sketches
    )
    assert Design.feature_timeline == Document.feature_timeline
    (Solid,) = Document.bodies
    assert Stock.final_feature_id == Solid.final_feature_id
    (Owner,) = (
        StepValue
        for StepValue in Document.feature_timeline
        if StepValue.id == Solid.final_feature_id
    )
    assert isinstance(Owner.definition, SweepFeature) and Owner.sketch_id is not None
    Sketches = {Sketch.id: Sketch for Sketch in Document.sketches}
    Section = Sketches[Owner.sketch_id]
    Trajectory = Sketches[Owner.definition.PathSketchId]
    Request = KSweepCases[Index]
    assert (Section.name, Trajectory.name, Owner.name) == Request.LabelsValue
    (Density,) = (Driver for Driver in Document.parameters if Driver.name == "Density")
    assert Density.owner_id == Solid.id and Density.value.unit == "kg/m3"
    assert Density.value.value == Approx(Request.DensityValue)
    return Document


# exact reconstruction must preserve the encoder while only measured bytes may reach the destination
def CheckSweepWrite(
    Document: CadDocument, Payload: bytes, Options: WriteOptions, Index: int
) -> None:
    Request = KSweepCases[Index]
    Replay = CadDocument.from_json(Document.to_json())
    assert Replay == Document
    Candidate = PrepareNative(Replay, BytesIO(), Request.WrittenAt, Options)
    assert Candidate.BytesValue == Payload
    if Options.values["solidworks_quick_deflate"] or Request not in KMeasuredSweeps:
        Refused = BytesIO(b"untouched")
        with ExpectError(ValueError, match="no unique exact native measurement"):
            _ = WriteDocument(
                Replay,
                Refused,
                destination_format="solidworks.sldprt",
                values=Options.values,
            )
        assert Refused.getvalue() == b"untouched" and Refused.tell() == 0
    else:
        CheckSweepMass(Replay.bodies[0], Index)
        Output = BytesIO()
        Result = WriteDocument(
            Replay,
            Output,
            destination_format="solidworks.sldprt",
            values=Options.values,
        )
        assert (
            Result.vendor_loadable and Result.application_usable and not Result.dropped
        )
        assert Output.getvalue() == Payload


# the finite section shifts the mass centroid away from the centroid of the path alone
@MarkTests.parametrize("Quick", (False, True))
@MarkTests.parametrize("Index", range(len(KSweepCases)))
def TestSweepSolid(Quick: bool, Index: int) -> None:
    Request = KSweepCases[Index]
    Payload, Options = MakeSweepInput(Index, Quick)
    Document = ReadSweep(Payload, Index)
    assert Document.brep is not None and not Document.brep_payloads
    (Solid,) = Document.bodies
    Radius, Major = Request.DiameterValue / 2, Request.RadiusValue
    AssertSweep(Document.brep, Solid, Radius, Major)
    Length = PiValue * Major / 2
    Volume = Length * PiValue * Radius**2
    Surface = 2 * PiValue * Radius * (Length + Radius)
    CenterX = (4 * Major**2 + Radius**2) / (2 * PiValue * Major)
    assert Solid.topology.volume == Approx(Volume, rel=1e-10)
    assert Solid.topology.surface_area == Approx(Surface, rel=1e-10)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(
        (CenterX, Major - CenterX, 0), abs=1e-9
    )
    assert Solid.attributes["solidworks.body_mass_kg"] == Approx(
        Volume * Request.DensityValue / 1e9, rel=1e-10
    )
    CheckSweepWrite(Document, Payload, Options, Index)
