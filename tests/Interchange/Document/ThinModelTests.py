from io import BytesIO as ByteStream
from json import dumps as DumpJson, loads as LoadJson

from pytest import mark as TestMark, raises as RaisesError

from convert.adapters.freecad.Adapter import CheckFeatures
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Thin.FeatureThinExt import ThinExtrude
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch, SketchEntity
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# complete document reconstruction must retain all wall bindings and reject contradictions before writer admission
@TestMark.parametrize(
    "FieldPath,ValueData,IsValid",
    (
        ((), None, True),
        (
            ("feature_timeline", "$tuple", 0, "definition", "SecondWallParameterId"),
            "first-wall",
            False,
        ),
        (("feature_timeline", "$tuple", 0, "definition", "WallMode"), 3, False),
        (("feature_timeline", "$tuple", 0, "definition", "WallMode"), True, False),
        (("parameters", "$tuple", 2, "value", "value"), -1.0, False),
        (("parameters", "$tuple", 2, "owner_id"), "other-feature", False),
        (
            ("parameters", "$tuple", 2, "role"),
            {"$enum": "ParameterRole", "value": "reference"},
            False,
        ),
        (
            ("feature_timeline", "$tuple", 0, "definition", "ProfileEntityId"),
            "missing-line",
            False,
        ),
        (
            ("sketches", "$tuple", 0, "closed_profile_entity_ids"),
            {"$tuple": [{"$tuple": ["profile-line"]}]},
            False,
        ),
    ),
)
def TestThinModel(
    FieldPath: tuple[str | int, ...], ValueData: object, IsValid: bool
) -> None:
    Params = tuple(
        Parameter(
            Identity,
            Identity,
            ParameterValue(Magnitude, ValueKind.KLength, "mm"),
            role=ParameterRole.KDriving,
            owner_id="thin",
        )
        for Identity, Magnitude in (
            ("depth", 5.7),
            ("first-wall", 1.2),
            ("second-wall", 0.4),
        )
    )
    Definition = ThinExtrude(
        "depth", "first-wall", "second-wall", "profile-line", 1, False
    )
    Document = CadDocument(
        CadSource("kit.cad.json", "neutral-thin.json", "0" * 64),
        (Configuration("config", "Default", True),),
        Params,
        (SupportPlane("plane", "Front Plane", KTransformIdentity),),
        (
            Sketch(
                "sketch",
                "Line",
                "plane",
                (
                    SketchEntity(
                        "profile-line",
                        "line",
                        LineGeometry(PlaneVector(0, 0), PlaneVector(17.3, 0)),
                    ),
                ),
            ),
        ),
        (),
        (
            FeatureStep(
                "thin",
                "Wall",
                FeatureKind.KExtrusion,
                0,
                sketch_id="sketch",
                parameter_ids=tuple(Value.id for Value in Params),
                operation=BooleanOp.KCreate,
                definition=Definition,
                OutputBodyIds=("body",),
            ),
        ),
        (DesignBody("body", "Wall", "thin"),),
    )
    Manifest = LoadJson(Document.to_json())
    if FieldPath:
        Cursor = Manifest
        for PartValue in FieldPath[:-1]:
            Cursor = Cursor[PartValue]
        Cursor[FieldPath[-1]] = ValueData
    if not IsValid:
        with RaisesError(ValueError):
            CadDocument.from_json(DumpJson(Manifest)).assert_valid()
        return
    Readback = CadDocument.from_json(DumpJson(Manifest))
    Readback.assert_valid()
    assert Readback == Document and not isinstance(
        Readback.feature_timeline[0].definition, ExtrudeFeature
    )
    assert not SldprtWriter().supports(Readback, ByteStream())
    with RaisesError(ValueError, match="editable required features"):
        _ = CheckFeatures(Readback)
