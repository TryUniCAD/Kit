from dataclasses import replace as Replace
from hashlib import sha256 as ShaDigest
from typing import cast as CastValue

import pytest as Pytest

from convert.Commands.CheckStep import CheckStep
from convert.adapters.freecad.Protocol import KFeatureWriteTypeIds
from convert.Formats.Fusion.EntityCodec.Model.MatrixValue import MatrixValue
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.document.Models.DocumentModel import CadDocument
from interchange.document.Validation.DocumentDefValidate import GetDefErrors
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.Move.FeatureBoundMove import BoundMove
from interchange.Features.Move.MoveValues import GetMoveValues
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Api.ApiFusionAssemblyTests import KRequiresCodec
from tests.Convert.Api.Fusion.MoveNative.MoveArchive import (
    ChangeAsmPoint,
    ChangeAsmTerm,
    ChangeField,
    KMoveCases,
    KMoveRoot,
)
from tests.Convert.FusionRead import OpenResearch


# saved native baselines and edited values must retain live dependency and body identities through the sdk
@KRequiresCodec
@Pytest.mark.parametrize("Sample,Checksum,Distance,StartState,EndState", KMoveCases)
def CheckMoveLive(
    Sample: str, Checksum: str, Distance: float, StartState: int, EndState: int
) -> None:
    Source = KMoveRoot / Sample
    assert ShaDigest(Source.read_bytes()).hexdigest() == Checksum
    Document = OpenResearch(Source, StrictMode=False)
    Feature = Document.feature_timeline[-1]
    Definition = Feature.definition
    assert isinstance(Definition, BoundMove) and Feature.name == "RecipeFeature"
    Params = {Value.id: Value for Value in Document.parameters}
    Picks = {Value.id: Value for Value in Document.selections}
    assert GetMoveValues(Feature, Definition, Params, Picks) == SpaceVector(
        Distance, 0, 0
    )
    AxisValue = Params[Definition.TranslationParameterIds[0]]
    assert AxisValue.name == "d6" and AxisValue.expression is not None
    assert (
        AxisValue.expression.source == "dx_mm"
        and len(AxisValue.expression.parameter_ids) == 1
    )
    Driver = Params[AxisValue.expression.parameter_ids[0]]
    assert Driver.name == "dx_mm" and Driver.value.value * 10 == Distance
    for Identity, NativeName in zip(
        Definition.TranslationParameterIds[1:], ("d7", "d8"), strict=True
    ):
        Param = Params[Identity]
        assert Param.name == NativeName and Param.expression is not None
        assert Param.expression.source == "0 mm" and not Param.expression.parameter_ids
    PickValue = Picks[Definition.BodySelectionIds[0]]
    assert PickValue.name == "SeedBody" and PickValue.query["native_body_id"] == 296
    assert (
        PickValue.query["native_anchor_id"] == 302
        and PickValue.query["native_source_id"] == 264
    )
    assert PickValue.query["source_feature_id"] == Document.feature_timeline[-2].id
    AssertMoveBody(Document, Distance, StartState, EndState)
    assert CadDocument.from_json(Document.to_json()) == Document
    assert not GetDefErrors(Feature, {}, Picks, Params, {}, {})
    with Pytest.raises(ValueError, match="IncompleteFeature"):
        CheckStep(Feature, {}, Picks, Params, {}, {})


# exact translated topology must carry the independently checked history and fully typed nested name evidence
def AssertMoveBody(
    Document: CadDocument, Distance: float, StartState: int, EndState: int
) -> None:
    assert KFeatureWriteTypeIds[FeatureKind.KMove] == frozenset()
    assert len(Document.bodies) == 1 and Document.brep is not None
    BodyValue = Document.bodies[0]
    assert BodyValue.final_feature_id == Document.feature_timeline[-1].id
    assert (BodyValue.topology.volume, BodyValue.topology.surface_area) == (
        8000.0,
        2800.0,
    )
    assert (
        BodyValue.topology.face_count,
        BodyValue.topology.edge_count,
        BodyValue.topology.vertex_count,
    ) == (6, 12, 8)
    Bounds = BodyValue.topology.bounding_box
    assert Bounds is not None and Bounds.minimum == SpaceVector(Distance, 0, 0)
    assert Bounds.maximum == SpaceVector(Distance + 40, 20, 10)
    assert BodyValue.attributes["fusion.move.copy"] is False
    assert BodyValue.attributes["fusion.move.start_model_history_state"] == StartState
    assert BodyValue.attributes["fusion.move.end_model_history_state"] == EndState
    Evidence = BodyValue.attributes["fusion.move.asm_nested_names"]
    assert (
        isinstance(Evidence, tuple)
        and len(CastValue(tuple[object, ...], Evidence)) == 6
    )


# unsupported saved method space references state or cache must retain native history without a baked move
@KRequiresCodec
@Pytest.mark.parametrize(
    "ObjectId,FieldName,Value",
    (
        (312, "moveMethodType", 1),
        (312, "moveDirectionType", 0),
        (312, "translateSharedFirstComponentFrame", True),
        (312, "translateY", LocalRef(319)),
        (312, "rParentFeature", LocalRef(264)),
        (304, "startModelHS", 8),
        (305, "xRefAssetHash", 1),
        (302, "rOwnFeature", LocalRef(304)),
        (319, "value", 2.0),
        (
            312,
            "moveTransform",
            MatrixValue(
                (
                    1.0,
                    0.0,
                    0.0,
                    99.0,
                    0.0,
                    1.0,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    1.0,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    1.0,
                )
            ),
        ),
    ),
)
def CheckMoveGuard(ObjectId: int, FieldName: str, Value: KEntityValue) -> None:
    Document = OpenResearch(
        ChangeField(KMoveRoot / KMoveCases[0][0], ObjectId, FieldName, Value),
        StrictMode=False,
    )
    assert Document.feature_timeline[-1].definition is None
    assert not Document.bodies and Document.brep is None
    assert any(
        Entry.code == "fusion.move.unsupported" for Entry in Document.diagnostics
    )


# nested generic metadata cannot be normalized when its component identities or reciprocal owner are damaged
@KRequiresCodec
@Pytest.mark.parametrize("ModeValue", ("mixed_identity", "owner"))
@Pytest.mark.parametrize("Sample,Checksum,Distance,StartState,EndState", KMoveCases)
def CheckMoveNames(
    Sample: str,
    Checksum: str,
    Distance: float,
    StartState: int,
    EndState: int,
    ModeValue: str,
) -> None:
    _ = Checksum, Distance
    Document = OpenResearch(
        ChangeAsmTerm(KMoveRoot / Sample, StartState, EndState, ModeValue),
        StrictMode=False,
    )
    assert Document.feature_timeline[-1].definition is None
    assert not Document.bodies and Document.brep is None
    assert any(
        Entry.code == "fusion.move.unsupported" for Entry in Document.diagnostics
    )


# invalid kind ownership or missing body linkage must fail validation after native archive deserialization
@KRequiresCodec
@Pytest.mark.parametrize("Broken", ("kind", "parameter", "selection"))
def CheckMoveModel(Broken: str) -> None:
    Document = OpenResearch(KMoveRoot / KMoveCases[0][0], StrictMode=False)
    Feature = Document.feature_timeline[-1]
    Definition = Feature.definition
    assert isinstance(Definition, BoundMove)
    Params = {Value.id: Value for Value in Document.parameters}
    Picks = {Value.id: Value for Value in Document.selections}
    if Broken == "kind":
        Feature = Replace(Feature, kind=FeatureKind.KScale)
    elif Broken == "parameter":
        _ = Params.pop(Definition.TranslationParameterIds[0])
    else:
        _ = Picks.pop(Definition.BodySelectionIds[0])
    assert GetDefErrors(Feature, {}, Picks, Params, {}, {})


# real archive geometry corruption must block a faithful move even when the native control graph remains healthy
@KRequiresCodec
@Pytest.mark.parametrize("Sample,Checksum,Distance,StartState,EndState", KMoveCases)
def CheckMoveGeom(
    Sample: str, Checksum: str, Distance: float, StartState: int, EndState: int
) -> None:
    _ = Checksum, Distance
    Document = OpenResearch(
        ChangeAsmPoint(KMoveRoot / Sample, StartState, EndState), StrictMode=False
    )
    assert Document.feature_timeline[-1].definition is None
    assert not Document.bodies and Document.brep is None
    assert any(
        Value.code == "fusion.move.unsupported" and "vertices disagree" in Value.message
        for Value in Document.diagnostics
    )
