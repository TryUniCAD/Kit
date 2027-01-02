from dataclasses import replace as ReplaceValue
from io import BytesIO

from pytest import approx as NearValue, mark as TestMark, raises as RaisesError

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import ParseXml
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.PrepareAxis import (
    PrepareAxis,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.JoinedAxis.HingeRecords import AssertHinge
from tests.Convert.Solidworks.JoinedAxis.MakeAxisDoc import (
    KAxisPlate,
    KAxisSeed,
    MakeAxisDoc,
)
from tests.Convert.Solidworks.JoinedBoss.JoinedPrepTests import KJoinStreams
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import KStockBounds

# a fixed creation time allows exact comparisons across equivalent source units
KAxisTime = 1795164617


# internal preparation must leave the sink untouched while returning a complete archive for inspection
def HingeBytes(Model: CadDocument) -> bytes:
    Locator = rf"C:\KitSdkCandidates\{Model.metadata['name']}.SLDPRT"
    Settings = WriteOptions(values={"final_destination": Locator})
    Target = BytesIO()
    Candidate = PrepareAxis(Model, Target, KAxisTime, Settings)
    assert Target.getvalue() == b""
    Archive = SldprtArchive.from_bytes(Candidate.BytesValue)
    assert tuple(Archive.streams) == KJoinStreams
    assert Archive.streams == Candidate.StreamsValue
    return Candidate.BytesValue


# the disclosed envelope and height contrasts measured these endpoints before the next datum existed
@TestMark.parametrize(
    ("NameValue", "Height", "Start", "Finish"),
    (
        ("HingeEnvelope", 12.25, 0.0128625, -0.0006125000000000002),
        ("HingeShort", 8.625, 0.009056250000000002, -0.0004312500000000002),
        ("HingeTall", 20.375, 0.021393750000000003, -0.0010187500000000006),
    ),
)
def TestHingeWire(NameValue: str, Height: float, Start: float, Finish: float) -> None:
    Raised: KStockBounds = (*KAxisSeed[:4], Height)
    Model = MakeAxisDoc(NameValue, Raised=Raised)
    Restored = CadDocument.from_json(Model.to_json())
    assert Restored == Model
    Definition = Restored.feature_timeline[-1].definition
    assert isinstance(Definition, PlaneAxis)
    assert Definition.StartMm == SpaceVector(0, 0, Start / 0.001)
    assert Definition.EndMm == SpaceVector(0, 0, Finish / 0.001)
    Payload = HingeBytes(Restored)
    Metric = MakeAxisDoc(NameValue, Raised=Raised, Metres=True)
    assert HingeBytes(CadDocument.from_json(Metric.to_json())) == Payload
    AssertHinge(
        SldprtArchive.from_bytes(Payload), KAxisPlate, Raised, KAxisTime, Start, Finish
    )


# an independently sized plate must drive both transverse display widths and retain its authored axis label
def TestAxisResize() -> None:
    Plate: KStockBounds = (0, 0, 160, 72, 4)
    Raised: KStockBounds = (7, 9, 28, 17, 15)
    Model = MakeAxisDoc("HingeResize", Plate, Raised)
    First, Second, Final = Model.feature_timeline
    Renamed = ReplaceValue(Final, id="axis:other", name="PivotPin")
    Changed = ReplaceValue(Model, feature_timeline=(First, Second, Renamed))
    Archive = SldprtArchive.from_bytes(HingeBytes(Changed))
    Roots = ReadNativeLink(Archive, 0, ReadSource=False).ResolvedValue.RootsValue
    Hinge = RequireNative(Roots[-1], "moRefAxis_c")
    assert ReadNativeName(Hinge) == "PivotPin"
    Keywords = ParseXml(Archive.require(KeywordsStream))
    (Indexed,) = Keywords.findall("Feature[@Type='Axis']")
    assert Indexed.get("Name") == "PivotPin"
    Fields = RequireNative(
        Hinge.FieldsValue["f700"], "moPlaneInterAxisData_c"
    ).FieldsValue
    Upper = RequireNative(Fields["f80"], "moPlaneRef_w")
    Right = RequireNative(Fields["f88"], "moPlaneRef_w")
    assert Upper.FieldsValue["fb0"] == NearValue(0.088)
    assert Right.FieldsValue["fc0"] == NearValue(0.0396)


# a neutral line can remain on both planes while its direction or finite clipping contradicts the selected display
def TestAxisGuards() -> None:
    Model = MakeAxisDoc("HingeGuard")
    First, Second, Hinge = Model.feature_timeline
    AxisValue = Hinge.definition
    assert isinstance(AxisValue, PlaneAxis)
    Reverse = ReplaceValue(AxisValue, StartMm=AxisValue.EndMm, EndMm=AxisValue.StartMm)
    Shorter = ReplaceValue(AxisValue, EndMm=SpaceVector(0, 0, -0.25))
    for Invalid in (
        ReplaceValue(Hinge, definition=Reverse),
        ReplaceValue(Hinge, definition=Shorter),
        ReplaceValue(Hinge, name="seedboss"),
        ReplaceValue(Hinge, input_feature_ids=(Second.id,)),
        ReplaceValue(Hinge, suppressed=True),
    ):
        with RaisesError(ValueError):
            _ = HingeBytes(
                ReplaceValue(Model, feature_timeline=(First, Second, Invalid))
            )


# crossing both ordered selections still yields a valid intersection but no longer the measured principal clip
def TestAxisPicks() -> None:
    Model = MakeAxisDoc("HingePicks")
    First, Second, Hinge = Model.feature_timeline
    Upper, Right = Model.selections
    AxisValue = Hinge.definition
    assert isinstance(AxisValue, PlaneAxis)
    Crossed = PlaneAxis(Right.id, Upper.id, AxisValue.EndMm, AxisValue.StartMm)
    Backward = ReplaceValue(
        Hinge, definition=Crossed, selection_ids=(Right.id, Upper.id)
    )
    Swapped = ReplaceValue(
        Model, selections=(Right, Upper), feature_timeline=(First, Second, Backward)
    )
    assert Swapped.validate() == ()
    Moved = MakeAxisDoc("HingePicks", (1, 0, 120, 90, 5.75))
    Indirect = ReplaceValue(Upper, query={"alternate": "edge"})
    for Invalid in (Swapped, Moved, ReplaceValue(Model, selections=(Indirect, Right))):
        with RaisesError(ValueError):
            _ = HingeBytes(Invalid)
