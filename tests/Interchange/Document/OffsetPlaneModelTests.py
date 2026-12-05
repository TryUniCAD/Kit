from dataclasses import replace as ReplaceValue
from io import BytesIO as ByteStream
from json import dumps as DumpJson, loads as LoadJson

from pytest import mark as TestMark, raises as RaisesError

from convert.api import write_document as WriteDocument
from convert.adapters.freecad.Adapter import CheckFeatures, FreeCadAdapter
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureKinds import NativeFeature, RefPlaneFeature
from interchange.Features.Planes.FeatureOffsetPlane import OffsetPlane
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Planes.OffsetPlaneValues import GetOffsetFrame
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# complete neutral controls exercise every public boundary without native fixture dependencies
def MakeOffsetDoc() -> CadDocument:
    Parent = Transform(
        SpaceVector(3, 4, 5),
        SpaceVector(0, 1, 0),
        SpaceVector(0, 0, 1),
        SpaceVector(1, 0, 0),
    )
    Definition = OffsetPlane("result", "parent", "distance")
    StepValue = FeatureStep(
        "offset",
        "Offset",
        FeatureKind.KReference,
        1,
        input_feature_ids=("base",),
        parameter_ids=("distance",),
        definition=Definition,
        attributes={"native_type": "plane"},
    )
    ControlValue = Parameter(
        "distance",
        "Renamed authored control",
        ParameterValue(2.5, ValueKind.KLength, "cm"),
        role=ParameterRole.KDriving,
        owner_id="offset",
    )
    Frames = (
        SupportPlane("parent", "Untranslated parent label", Parent),
        SupportPlane(
            "result",
            "Offset",
            ReplaceValue(Parent, origin=SpaceVector(28, 4, 5)),
            offset_parameter_id="distance",
        ),
    )
    return CadDocument(
        CadSource("kit.cad.json", "independent-offset.json", "0" * 64),
        (Configuration("default", "Default", True),),
        (ControlValue,),
        Frames,
        (),
        (),
        (
            FeatureStep(
                "base",
                "Principal",
                FeatureKind.KReference,
                0,
                definition=NativeFeature("kit.cad.json", "principal-plane"),
                attributes={"native_type": "plane"},
            ),
            StepValue,
        ),
        (),
    )


# complete independently authored documents exercise live links and prevent stale frames from becoming portable intent
@TestMark.parametrize(
    "ChangePath,NewValue",
    (
        ((), None),
        (("parameters", "$tuple", 0, "owner_id"), "wrong-owner"),
        (
            ("parameters", "$tuple", 0, "role"),
            {"$enum": "ParameterRole", "value": "reference"},
        ),
        (("parameters", "$tuple", 0, "value", "value"), 0.0),
        (("parameters", "$tuple", 0, "value", "value"), -1.0),
        (("parameters", "$tuple", 0, "value", "unit"), "rad"),
        (("support_planes", "$tuple", 1, "offset_parameter_id"), None),
        (("support_planes", "$tuple", 1, "transform", "origin", "x"), 9.0),
        (
            ("feature_timeline", "$tuple", 1, "input_feature_ids"),
            {"$tuple": ["offset"]},
        ),
        (("feature_timeline", "$tuple", 1, "input_feature_ids"), {"$tuple": []}),
        (("feature_timeline", "$tuple", 1, "definition", "ReferencePlaneId"), "result"),
    ),
)
def TestOffsetModel(ChangePath: tuple[str | int, ...], NewValue: object) -> None:
    Document = MakeOffsetDoc()
    Manifest = LoadJson(Document.to_json())
    if ChangePath:
        Cursor = Manifest
        for Segment in ChangePath[:-1]:
            Cursor = Cursor[Segment]
        Cursor[ChangePath[-1]] = NewValue
        with RaisesError(ValueError):
            CadDocument.from_json(DumpJson(Manifest)).assert_valid()
        return
    Document.assert_valid()
    assert CadDocument.from_json(Document.to_json()) == Document


# parameter edits must rebuild the whole current plane before document validation can accept them
def TestOffsetLive() -> None:
    Document = MakeOffsetDoc()
    StepValue = Document.feature_timeline[1]
    Definition = StepValue.definition
    assert isinstance(Definition, OffsetPlane)
    ControlValue = Document.parameters[0]
    Frames = Document.support_planes
    Document.assert_valid()
    assert CadDocument.from_json(Document.to_json()) == Document
    Changed = ReplaceValue(
        Document,
        parameters=(
            ReplaceValue(
                ControlValue, value=ParameterValue(3.25, ValueKind.KLength, "cm")
            ),
        ),
    )
    assert Changed.validate()
    Updated = GetOffsetFrame(
        StepValue,
        Definition,
        {Value.id: Value for Value in Changed.parameters},
        {Value.id: Value for Value in Changed.support_planes},
    )
    Changed = ReplaceValue(
        Changed, support_planes=(Frames[0], ReplaceValue(Frames[1], transform=Updated))
    )
    Changed.assert_valid()
    assert Updated.origin == SpaceVector(35.5, 4, 5)
    assert CadDocument.from_json(Changed.to_json()) == Changed
    Legacy = ReplaceValue(
        Document,
        feature_timeline=(
            Document.feature_timeline[0],
            ReplaceValue(
                StepValue,
                definition=RefPlaneFeature(
                    "result", "parent", Document.parameters[0].value
                ),
            ),
        ),
    )
    Payload = Legacy.to_json()
    assert '"ReferencePlaneFeature"' in Payload and '"OffsetPlane"' not in Payload
    assert CadDocument.from_json(Payload).to_json() == Payload


# unsupported native writers must refuse the bound definition before any target bytes are changed
def TestOffsetWrite() -> None:
    Document = MakeOffsetDoc()
    Frames = Document.support_planes
    for Candidate in (
        Document,
        ReplaceValue(
            Document,
            metadata={},
            feature_timeline=tuple(
                ReplaceValue(Value, attributes={})
                for Value in Document.feature_timeline
            ),
            support_planes=tuple(
                ReplaceValue(Value, attributes={}) for Value in Frames
            ),
        ),
    ):
        assert not SldprtWriter().supports(Candidate, ByteStream())
        with RaisesError(ValueError):
            _ = CheckFeatures(Candidate)
        for Writer in (SldprtWriter(), FreeCadAdapter()):
            Target = ByteStream(b"preserved")
            with RaisesError(ValueError):
                _ = Writer.write(Candidate, Target)
            assert Target.getvalue() == b"preserved" and Target.tell() == 0
        for FormatId in ("solidworks.sldprt", "freecad.fcstd"):
            Target = ByteStream(b"preserved")
            with RaisesError(ValueError):
                _ = WriteDocument(
                    Candidate, Target, destination_format=FormatId, allow_carrier=False
                )
            assert Target.getvalue() == b"preserved" and Target.tell() == 0
