from dataclasses import replace as Replace
from hashlib import sha256 as ShaDigest
from math import pi as PiValue
from pathlib import Path as FilePath

import pytest as Pytest

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.freecad.Adapter import FreeCadAdapter
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.Hole.BoundHoleValues import GetHoleValues
from interchange.Features.Hole.FeatureBoundHole import BoundHole
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Api.ApiFusionAssemblyTests import KRequiresCodec
from tests.Convert.Api.Fusion.HoleIntent.HoleArchive import (
    ChangeHoleFile,
    KHoleCases,
    KHoleRoot,
)
from tests.Convert.FusionRead import OpenResearch


# actual independently saved diameter and depth edits must retain complete bound hole intent without claiming a current solid
@KRequiresCodec
@Pytest.mark.parametrize("Sample,Checksum,Diameter,Depth", KHoleCases)
def CheckHoleIntent(Sample: str, Checksum: str, Diameter: float, Depth: float) -> None:
    Source = KHoleRoot / Sample
    Payload = Source.read_bytes()
    assert ShaDigest(Payload).hexdigest() == Checksum
    Document = OpenResearch(Source, StrictMode=False)
    Feature = Document.feature_timeline[-1]
    assert (
        Feature.kind == FeatureKind.KHole
        and Feature.name == "RecipeFeature"
        and Feature.operation == BooleanOp.KCutOperation
    )
    assert isinstance(Feature.definition, BoundHole)
    assert GetHoleValues(
        Feature,
        Feature.definition,
        {Value.id: Value for Value in Document.parameters},
        {Value.id: Value for Value in Document.selections},
    ) == (
        Diameter * 10,
        Depth * 10,
        PiValue,
        SpaceVector(10, 10, 10),
        SpaceVector(0, 0, -1),
    )
    Params = {Value.id: Value for Value in Document.parameters}
    assert len(Params) == 9 and all(
        Params[Identity].owner_id == Feature.id for Identity in Feature.parameter_ids
    )
    assert (
        Params[Feature.definition.DiameterParameterId].value.value,
        Params[Feature.definition.DiameterParameterId].value.unit,
    ) == (Diameter, "cm")
    assert (
        Params[Feature.definition.DepthParameterId].value.value,
        Params[Feature.definition.DepthParameterId].value.unit,
    ) == (Depth, "cm")
    assert Params[Feature.definition.TipAngleParameterId].value.unit == "rad"
    assert (
        Feature.definition.EndCondition == "blind"
        and Feature.definition.PositionMode == "non_associative_point"
    )
    assert not Document.bodies and Document.brep is None and not Feature.OutputBodyIds
    assert {Value.code for Value in Document.diagnostics} == {
        "fusion.assembly.unsupported",
        "fusion.history.partial",
        "fusion.extrude.body_unsupported",
    }
    assert Document.metadata["fusion.read_only"] is True
    assert (
        len(Document.brep_payloads) == 1 and Document.brep_payloads[0].data == Payload
    )
    assert CadDocument.from_json(Document.to_json()) == Document


# native and direct target writers must refuse both marked and marker stripped partial intent before replacing any existing target
@KRequiresCodec
@Pytest.mark.parametrize("Stripped", (False, True))
def CheckHoleWrite(TmpPath: FilePath, Stripped: bool) -> None:
    Document = OpenResearch(KHoleRoot / KHoleCases[0][0], StrictMode=False)
    if Stripped:
        Document = Replace(Document, metadata={})
    Target = TmpPath / "Existing.FCStd"
    _ = Target.write_bytes(b"existing target")
    with Pytest.raises(ValueError):
        _ = EncodeDocument(Document)
    with Pytest.raises(ValueError):
        _ = FreeCadAdapter().write(Document, Target, WriteOptions(overwrite=True))
    assert Target.read_bytes() == b"existing target"


# whole document role lineage frame association and operation contradictions must be rejected after the genuine archive has decoded
@KRequiresCodec
@Pytest.mark.parametrize(
    "Fault",
    (
        "body_role",
        "source_lineage",
        "support_role",
        "support_recipe",
        "point_role",
        "point_link",
        "point_mode",
        "point_frame",
        "support_frame",
        "direction",
        "operation",
        "sketch",
        "outputs",
        "suppressed",
    ),
)
def CheckHoleRoles(Fault: str) -> None:
    Document = OpenResearch(KHoleRoot / KHoleCases[0][0], StrictMode=False)
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, BoundHole)
    Definition = Feature.definition
    Changed = dict((Value.id, Value) for Value in Document.selections)
    BodyValue, Support, Position = (
        Changed[Identity]
        for Identity in (
            Definition.BodySelectionIds[0],
            Definition.SupportSelectionId,
            Definition.PositionSelectionId,
        )
    )
    if Fault in ("body_role", "source_lineage"):
        Changed[BodyValue.id] = Replace(
            BodyValue,
            query={
                **BodyValue.query,
                ("kind" if Fault == "body_role" else "source_feature_id"): (
                    "historical_face"
                    if Fault == "body_role"
                    else Document.feature_timeline[0].id
                ),
            },
        )
    elif Fault in ("support_role", "support_recipe", "support_frame"):
        Changed[Support.id] = Replace(
            Support,
            query={
                **Support.query,
                (
                    "kind"
                    if Fault == "support_role"
                    else (
                        "source_body_identity" if Fault == "support_recipe" else "frame"
                    )
                ): (
                    "historical_body"
                    if Fault == "support_role"
                    else {"wrong": 1} if Fault == "support_recipe" else None
                ),
            },
        )
    elif Fault in ("point_role", "point_link", "point_mode"):
        Changed[Position.id] = Replace(
            Position,
            query={
                **Position.query,
                (
                    "kind"
                    if Fault == "point_role"
                    else (
                        "support_selection_id"
                        if Fault == "point_link"
                        else "position_mode"
                    )
                ): (
                    "historical_body"
                    if Fault == "point_role"
                    else BodyValue.id if Fault == "point_link" else "vertex"
                ),
            },
        )
    elif Fault == "point_frame":
        Changed[Position.id] = Replace(Position, point=SpaceVector(20, 10, 10))
    else:
        Feature = (
            Replace(
                Feature, definition=Replace(Definition, Direction=SpaceVector(0, 0, 1))
            )
            if Fault == "direction"
            else (
                Replace(Feature, operation=BooleanOp.KJoin)
                if Fault == "operation"
                else (
                    Replace(Feature, sketch_id=Document.sketches[0].id)
                    if Fault == "sketch"
                    else (
                        Replace(Feature, OutputBodyIds=("invented",))
                        if Fault == "outputs"
                        else Replace(Feature, suppressed=True)
                    )
                )
            )
        )
    Mutated = Replace(
        Document,
        selections=tuple(Changed.values()),
        feature_timeline=(*Document.feature_timeline[:-1], Feature),
    )
    with Pytest.raises(ValueError):
        Mutated.AssertValid()


# typed real archive faults in source ownership controls and tool inputs must retain unsupported intent rather than producing a misleading hole
@KRequiresCodec
@Pytest.mark.parametrize(
    "ObjectId,FieldName,Value",
    (
        (305, "isFlipDir", True),
        (305, "bInside1", False),
        (305, "bThroughAll", True),
        (305, "HoleTapType", 1),
        (313, "refType", 18),
        (321, "axisTrackType", 9),
        (302, "rOwnFeature", LocalRef(305)),
        (333, "rrOwnerFeature", LocalRef(264)),
        (332, "value", 0.8),
        (335, "expression", "90 deg"),
        (339, "isPredecessorOK", False),
    ),
)
def CheckHoleFault(ObjectId: int, FieldName: str, Value: KEntityValue) -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    Payload = ChangeHoleFile(Source, ((ObjectId, FieldName, Value),))
    Document = OpenResearch(Payload, StrictMode=False)
    assert Document.feature_timeline[-1].definition is None
    assert not Document.bodies and Document.brep is None
    assert any(
        Value.code == "fusion.hole.intent_unsupported" for Value in Document.diagnostics
    )
