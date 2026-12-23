from hashlib import sha256 as ShaDigest
from io import BytesIO as ByteStream
from pathlib import Path as FilePath
from zipfile import ZipFile

import pytest as Pytest

from convert.Formats.Fusion.BodyInputs.ScaleControls import KScaleGuid, ReadScaleData
from convert.Formats.Fusion.DesignZip import KDesignPrefix, ReadDesignZip
from convert.Formats.Fusion.SelectionProxy import KSelectProxy, SelectCursor
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.BoundScaleValues import GetScaleValues
from interchange.Features.FeatureBoundScale import BoundScale
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Api.ApiFusionAssemblyTests import KRequiresCodec
from tests.Convert.FusionRead import OpenResearch

# genuine edited archives expose a live formula binding rather than the historical authoring ledger
KNativeCases = (
    (
        "ScaleBodyBaseline.f3d",
        "e3bc3302e11939165efdcb725ac9f78ce9ef930a399d874e1f66a02871a7e72d",
        2.0,
        64000.0,
        11200.0,
    ),
    (
        "ScaleBodyEditScaleFactor.f3d",
        "c7a96d3a1d182656042e3bec314c9dc2e2373dbe7823dd288f28f1b964872ae8",
        2.1,
        74088.0,
        12348.0,
    ),
)

# campaign inputs remain independent of the legacy scale controls used for compatibility
KNativeRoot = (
    FilePath(__file__).resolve().parents[3]
    / "re/CadCampaign20261204/FusionNative/Inputs"
)


# complete archive projection must preserve the scale owner dependency center and cache proven body
@KRequiresCodec
@Pytest.mark.parametrize("Sample,Checksum,Factor,Volume,AreaValue", KNativeCases)
def CheckScaleLive(
    Sample: str, Checksum: str, Factor: float, Volume: float, AreaValue: float
) -> None:
    InputPath = KNativeRoot / Sample
    assert ShaDigest(InputPath.read_bytes()).hexdigest() == Checksum
    Document = OpenResearch(InputPath, StrictMode=False)
    Feature = Document.feature_timeline[-1]
    Definition = Feature.definition
    assert isinstance(Definition, BoundScale) and Feature.name == "RecipeFeature"
    Params = {Value.id: Value for Value in Document.parameters}
    Picks = {Value.id: Value for Value in Document.selections}
    assert GetScaleValues(Feature, Definition, Params, Picks) == (
        SpaceVector(Factor, Factor, Factor),
        SpaceVector(0, 0, 0),
    )
    Param = Params[Definition.FactorParameterIds[0]]
    assert Param.owner_id == Feature.id and Param.expression is not None
    assert (
        Param.expression.source == "scale_factor"
        and len(Param.expression.parameter_ids) == 1
    )
    Driver = Params[Param.expression.parameter_ids[0]]
    assert Driver.name == "scale_factor" and Driver.value.value == Factor
    assert Picks[Definition.CenterSelectionId].query["kind"] == "component_origin_point"
    assert (
        Picks[Definition.BodySelectionIds[0]].query["source_feature_id"]
        == Document.feature_timeline[-2].id
    )
    assert len(Document.bodies) == 1 and Document.brep is not None
    BodyValue = Document.bodies[0]
    assert BodyValue.final_feature_id == Feature.id
    assert (BodyValue.topology.volume, BodyValue.topology.surface_area) == (
        Volume,
        AreaValue,
    )
    assert (
        BodyValue.topology.face_count,
        BodyValue.topology.edge_count,
        BodyValue.topology.vertex_count,
    ) == (6, 12, 8)
    assert CadDocument.from_json(Document.to_json()) == Document


# malformed repeated markers in a real archive must retain the input without qualifying a scale body
@KRequiresCodec
@Pytest.mark.parametrize("Sample,Checksum,Factor,Volume,AreaValue", KNativeCases)
@Pytest.mark.parametrize("SlotIndex", (0, 1))
def CheckPickMarks(
    Sample: str,
    Checksum: str,
    Factor: float,
    Volume: float,
    AreaValue: float,
    SlotIndex: int,
) -> None:
    _ = Checksum, Factor, Volume, AreaValue
    InputPath = KNativeRoot / Sample
    BulkData, Spans = ReadDesignZip(InputPath.read_bytes())
    Owners = {Value.ObjectId: Value for Value in Spans if Value.IsPrimary}
    FeatureId = next(
        Value.ObjectId for Value in Owners.values() if Value.ClassGuid == KScaleGuid
    )
    Fields = ReadScaleData(BulkData, Owners, FeatureId)
    Cursor = SelectCursor(BulkData, Owners, Fields.ProxyId, KSelectProxy)
    Offset = (
        Owners[Fields.ProxyId].PayloadOffset
        + 4
        + len(Cursor.DataValue)
        - (53 if SlotIndex == 0 else 41)
    )
    Wrong = (
        BulkData[:Offset]
        + (b"\2\1\0\0" if SlotIndex == 0 else b"\1\1\0\0")
        + BulkData[Offset + 4 :]
    )
    Stream = ByteStream()
    with ZipFile(InputPath) as Original, ZipFile(Stream, "w") as Mutated:
        BulkName = KDesignPrefix + "BulkStream.dat"
        for NameValue in Original.namelist():
            Mutated.writestr(
                NameValue, Wrong if NameValue == BulkName else Original.read(NameValue)
            )
    _ = Stream.seek(0)
    Document = OpenResearch(Stream, StrictMode=False)
    assert Document.feature_timeline[-1].definition is None
    assert not Document.bodies and Document.brep is None
    assert any(
        Value.code == "fusion.body_inputs.unsupported"
        and "trailer markers" in Value.message
        for Value in Document.diagnostics
    )
