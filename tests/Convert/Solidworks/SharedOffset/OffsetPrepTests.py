from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from pytest import mark as MarkTests

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    RequireNode,
    RequireRecord,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from tests.Convert.Solidworks.SharedOffset.CheckPlaneLink import (
    CheckPlaneDrive,
    CheckPlaneLink,
)
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import (
    KOffsetInputs,
    KOffsetReport,
    ReadOffsetCase,
)


# translation reverses in the inverse sketch frame while the base normal and the driving magnitude stay unchanged
def AssertOffGraph(
    Linked: NativeLink, Support: str, Distance: float, Reverse: bool
) -> None:
    Roots = tuple(
        Current for Current in Linked.ResolvedValue.RootsValue if Current is not None
    )
    Plane, Profile, Extrusion = Roots[-3:]
    assert NativeNodeId(Plane) < NativeNodeId(Profile) < NativeNodeId(Extrusion)
    PlaneData = RequireNode(Plane.FieldsValue["f6f8"], "moFaceRefPlnData_c")
    Fields = PlaneData.FieldsValue
    Wrapper = RequireRecord(Fields["f90"])
    AxisIndex = {"Front": 3, "Top": 2, "Right": 1}[Support]
    Principal = RequireNode(Wrapper["f58"], "moCompRefPlane_c")
    BaseId = FieldInt(RequireRecord(Principal.FieldsValue["ff0"]), "f00")
    (Parent,) = (
        Current for Current in Roots[:-3] if Current.FieldsValue.get("f08") == BaseId
    )
    assert ReadNativeName(Parent) == f"{Support} Plane"
    Owner = Linked.ConfigValue.RootValue
    CheckPlaneLink(Principal, Owner, Parent, AxisIndex)
    CheckPlaneLink(Profile.FieldsValue["pd_f78"], Owner, Plane, 0)
    CheckPlaneDrive(Plane, Distance, False)
    Signed = -Distance if Reverse else Distance
    assert Fields["fa0"] == int(Reverse)
    assert Fields["normal"] == {
        Coordinate: float(Position == AxisIndex)
        for Position, Coordinate in enumerate("xyz", 1)
    }
    assert Fields["root"] == {
        Coordinate: Signed if Position == AxisIndex else 0.0
        for Position, Coordinate in enumerate("xyz", 1)
    }
    Frame = RequireRecord(Fields["f20"])
    assert Frame["f68"] == -Signed
    assert Profile.FieldsValue["pd_ff0"] == Frame


# preparation must reproduce both independent windows runs without publishing an unmeasured file
@MarkTests.parametrize("Support", ("Front", "Top", "Right"))
@MarkTests.parametrize(
    "Variant", ("", "Edit", "Flip"), ids=("initial", "edited", "flipped")
)
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestOffsetPart(Support: str, Variant: str, Quick: bool) -> None:
    Label = Support + Variant
    Document, WrittenAt, Options = ReadOffsetCase(Label, Quick)
    Target = BytesIO()
    Prepared = PrepareOffPart(Document, Target, WrittenAt, Options)
    assert Target.getvalue() == b""
    Records = LoadJson(KOffsetReport.read_bytes())["records"]
    (Record,) = (
        Entry
        for Entry in Records
        if Entry["label"] == Label and Options.values.get(Entry["encoder"]) is True
    )
    Source = KOffsetInputs / f"{Label}.json"
    assert CalcSha(Source.read_bytes()).hexdigest() == Record["input_sha256"]
    Digest = CalcSha(Prepared.BytesValue).hexdigest()
    assert Digest == Record["archive_sha256"] == Record["first_archive_sha256"]
    Payload = SldprtArchive.from_bytes(Prepared.BytesValue)
    assert len(Payload.streams) == 10
    assert Payload.streams == Prepared.StreamsValue
    Driver = Document.parameters[0].value
    Distance = RequireScalar(Driver.value) * (0.001 if Driver.unit == "mm" else 1.0)
    CheckPlaneDrive(Prepared.SystemValue.FeatureValues[-1], Distance, True)
    AssertOffGraph(
        ReadNativeLink(Payload, 0),
        Support,
        Distance,
        (Support == "Top") != (Variant == "Flip"),
    )
