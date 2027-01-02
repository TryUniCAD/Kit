from pytest import approx as NearValue, mark as TestMark

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Records.RecordTopology import TopologyCounts
from tests.Convert.Solidworks.JoinedAxis.HingeWireTests import HingeBytes
from tests.Convert.Solidworks.JoinedAxis.MakeAxisDoc import (
    KAxisPlate,
    KAxisSeed,
    MakeAxisDoc,
)
from tests.Convert.Solidworks.JoinedAxisRead.CheckHinge import CheckHinge
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import KStockBounds
from tests.Convert.Solidworks.JoinedSolids.JoinedView import AssertProfile, AssertShell


# adding a datum must preserve both independent absolute depths and the previous solid producer
def AssertAxisStock(Document: CadDocument, Raised: KStockBounds) -> None:
    Plate, SeedBoss, _ = Document.feature_timeline
    assert Document.units is UnitSystem.KMillimeter
    assert (Plate.name, SeedBoss.name) == ("PlateBoss", "SeedBoss")
    assert (Plate.operation, SeedBoss.operation) == (BooleanOp.KCreate, BooleanOp.KJoin)
    assert not Plate.input_feature_ids and SeedBoss.input_feature_ids == (Plate.id,)
    (Result,) = Document.bodies
    assert Result.final_feature_id == SeedBoss.id
    for Owner, Driver, Profile, Bounds in zip(
        (Plate, SeedBoss),
        Document.parameters,
        Document.sketches,
        (KAxisPlate, Raised),
        strict=True,
    ):
        assert Owner.sketch_id == Profile.id
        assert Profile.support_plane_id == Document.support_planes[0].id
        assert Driver.name == "D1" and Driver.owner_id == Owner.id
        assert Owner.parameter_ids == (Driver.id,)
        assert (Driver.value.value, Driver.value.unit) == (Bounds[4] * 0.001, "m")
        assert Owner.definition == ExtrudeFeature(Driver.value)
        AssertProfile(Profile, Bounds)


# the three measured heights distinguish finite clipping from returning a constant reference line
@TestMark.parametrize("IncludeBrep", (False, True))
@TestMark.parametrize(
    ("NameValue", "Height"),
    (("HingeEnvelope", 12.25), ("HingeShort", 8.625), ("HingeTall", 20.375)),
)
def TestHingeRead(NameValue: str, Height: float, IncludeBrep: bool) -> None:
    Raised: KStockBounds = (*KAxisSeed[:4], Height)
    Authored = MakeAxisDoc(NameValue, Raised=Raised)
    Payload = HingeBytes(Authored)
    Document = OpenDocument(
        Payload, source_format=KPartFormatId, include_brep=IncludeBrep
    )
    Encoded = Document.to_json()
    Restored = CadDocument.from_json(Encoded)
    assert Restored == Document and Restored.to_json() == Encoded
    assert Restored.validate() == () and not Restored.brep_payloads
    CheckHinge(Restored, Authored, Payload)
    AssertAxisStock(Restored, Raised)
    (Result,) = Restored.bodies
    if IncludeBrep:
        assert Restored.brep is not None
        AssertShell(Restored.brep, Result)
        Volume = 120 * 90 * 5.75 + 11 * 9 * (Height - 5.75)
        assert Result.topology.volume == NearValue(Volume, rel=1e-12)
    else:
        assert Restored.brep is None and Result.topology == TopologyCounts()
        assert "solidworks.body_centroid_mm" not in Result.attributes
