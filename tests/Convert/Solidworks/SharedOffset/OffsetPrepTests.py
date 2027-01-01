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
def CheckOffsetGraph(
    Link: NativeLink, Base: str, Distance: float, Reverse: bool
) -> None:
    Roots = tuple(Node for Node in Link.ResolvedValue.RootsValue if Node is not None)
    Plane, Profile, Boss = Roots[-3:]
    assert NativeNodeId(Plane) < NativeNodeId(Profile) < NativeNodeId(Boss)
    Data = RequireNode(Plane.FieldsValue["f6f8"], "moFaceRefPlnData_c")
    Fields = Data.FieldsValue
    Wrapper = RequireRecord(Fields["f90"])
    Axis = {"Front": 3, "Top": 2, "Right": 1}[Base]
    Principal = RequireNode(Wrapper["f58"], "moCompRefPlane_c")
    BaseId = FieldInt(RequireRecord(Principal.FieldsValue["ff0"]), "f00")
    (Parent,) = (Node for Node in Roots[:-3] if Node.FieldsValue.get("f08") == BaseId)
    assert ReadNativeName(Parent) == f"{Base} Plane"
    Owner = Link.ConfigValue.RootValue
    CheckPlaneLink(Principal, Owner, Parent, Axis)
    CheckPlaneLink(Profile.FieldsValue["pd_f78"], Owner, Plane, 0)
    CheckPlaneDrive(Plane, Distance, False)
    Signed = -Distance if Reverse else Distance
    assert Fields["fa0"] == int(Reverse)
    assert Fields["normal"] == {
        Key: float(Position == Axis) for Position, Key in enumerate("xyz", 1)
    }
    assert Fields["root"] == {
        Key: Signed if Position == Axis else 0.0
        for Position, Key in enumerate("xyz", 1)
    }
    Frame = RequireRecord(Fields["f20"])
    assert Frame["f68"] == -Signed
    assert Profile.FieldsValue["pd_ff0"] == Frame


# preparation must reproduce both independent Windows runs without publishing an unmeasured file
@MarkTests.parametrize("Base", ("Front", "Top", "Right"))
@MarkTests.parametrize(
    "Variant", ("", "Edit", "Flip"), ids=("initial", "edited", "flipped")
)
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestOffsetPart(Base: str, Variant: str, Quick: bool) -> None:
    Label = Base + Variant
    Document, WrittenAt, Options = ReadOffsetCase(Label, Quick)
    Target = BytesIO()
    Prepared = PrepareOffPart(Document, Target, WrittenAt, Options)
    assert Target.getvalue() == b""
    Rows = LoadJson(KOffsetReport.read_bytes())["records"]
    (Record,) = (
        Row
        for Row in Rows
        if Row["label"] == Label and Options.values.get(Row["encoder"]) is True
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
    CheckOffsetGraph(
        ReadNativeLink(Payload, 0),
        Base,
        Distance,
        (Base == "Top") != (Variant == "Flip"),
    )
