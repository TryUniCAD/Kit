from dataclasses import replace as Replace
from hashlib import sha256 as ShaDigest
from pathlib import Path as FilePath
from typing import cast as CastValue
from zipfile import ZipFile

import pytest as Pytest

from convert import write_document as WriteDocument
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.State.DecodeState import DecodeState
from convert.adapters.registry.RegistryErrors import NotFoundError
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Metadata.WriteMetaWire import WriteMetaWire
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.BoundScaleValues import GetScaleValues
from interchange.Features.FeatureBoundScale import BoundScale
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Api.ApiFusionAssemblyTests import KRequiresCodec
from tests.Convert.Api.Fusion.MoveNative.MoveArchive import ReplaceMember
from tests.Convert.Api.ScaleNativeTests import KNativeCases, KNativeRoot
from tests.Convert.FusionRead import OpenResearch
from tests.Convert.Integration.Fusion.Scale.ScaleContradictionCases import KScaleFaults
from tests.Convert.Integration.Fusion.Scale.AlterScaleField import AlterScaleField


# a genuine archive must cross the public reader with live factors exact selected owners geometry and complete retained native state
@KRequiresCodec
def CheckScaleRead(TmpPath: FilePath) -> None:
    Source = KNativeRoot / KNativeCases[0][0]
    Payload = Source.read_bytes()
    assert ShaDigest(Payload).hexdigest() == KNativeCases[0][1]
    Document = OpenResearch(Source)
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, BoundScale)
    assert len(Document.feature_timeline) == 3 and len(Document.parameters) == 6
    assert len(Document.sketches[0].constraints) == 3
    assert Document.sketches[0].attributes["fusion.underconstrained"] is True
    assert GetScaleValues(
        Feature,
        Feature.definition,
        {Value.id: Value for Value in Document.parameters},
        {Value.id: Value for Value in Document.selections},
    ) == (SpaceVector(2, 2, 2), SpaceVector(0, 0, 0))
    Factor = next(
        Value
        for Value in Document.parameters
        if Value.id == Feature.definition.FactorParameterIds[0]
    )
    assert Factor.owner_id == Feature.id and Factor.expression is not None
    Driver = next(
        Value
        for Value in Document.parameters
        if Value.id in Factor.expression.parameter_ids
    )
    assert (
        Driver.name == "scale_factor"
        and Driver.value.value == 2
        and not Driver.owner_id
    )
    assert Document.brep is not None and not Document.brep.validate(
        frozenset(Value.id for Value in Document.bodies)
    )
    assert (
        Document.bodies[0].topology.volume,
        Document.bodies[0].topology.surface_area,
    ) == (64000, 11200)
    assert (
        Document.bodies[0].final_feature_id == Feature.id
        and Document.metadata["fusion.read_only"] is True
        and not Document.diagnostics
    )
    assert DecodeState(
        CastValue(dict[str, object], Document.metadata["fusion.native_state"])["model"]
    ) == ReadDocument(Payload)
    assert CadDocument.from_json(Document.to_json()) == Document
    Target = TmpPath / "Refused.f3d"
    _ = Target.write_bytes(b"existing target")
    with Pytest.raises(NotFoundError):
        _ = WriteDocument(Document, Target, overwrite=True)
    with Pytest.raises(ValueError, match="qualified authoring or native-state"):
        _ = EncodeDocument(Document)
    with Pytest.raises(ValueError, match="projection is read-only"):
        _ = EncodeDocument(
            Replace(
                Document,
                metadata={
                    "fusion.native_state": Document.metadata["fusion.native_state"]
                },
            )
        )
    assert Target.read_bytes() == b"existing target"


# independently saved edited archives retain all uninterpreted act tail bytes and must remain outside the strict scale profile
@KRequiresCodec
def CheckScaleEdit() -> None:
    Source = KNativeRoot / KNativeCases[1][0]
    Payload = Source.read_bytes()
    assert ShaDigest(Payload).hexdigest() == KNativeCases[1][1]
    Native = ReadDocument(Payload)
    Before = tuple(Value.BulkSlack for Value in Native.Segments)
    assert sum(map(len, Before)) == 2
    with Pytest.raises(
        ValueError,
        match="Native Scale strict projection retains unqualified bulk stream slack",
    ):
        _ = OpenResearch(Source)
    Partial = OpenResearch(Source, StrictMode=False)
    assert isinstance(Partial.feature_timeline[-1].definition, BoundScale)
    assert any(Value.code == "fusion.history.partial" for Value in Partial.diagnostics)
    assert tuple(Value.BulkSlack for Value in ReadDocument(Payload).Segments) == Before


# contradictions encoded into real archive members must fail the complete public reader without donor metadata or permissive fallback
@KRequiresCodec
@Pytest.mark.parametrize("ObjectId,FieldName,Value", KScaleFaults)
def CheckScaleFault(ObjectId: int, FieldName: str, Value: KEntityValue) -> None:
    Stream = AlterScaleField(
        KNativeRoot / KNativeCases[0][0], ObjectId, FieldName, Value
    )
    with Pytest.raises(ValueError):
        _ = OpenResearch(Stream)


# historical arbitrary annotations remain preserved metadata and cannot substitute for the live owned factor dependency
@KRequiresCodec
def CheckScaleNote() -> None:
    Source = KNativeRoot / KNativeCases[0][0]
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    Attribute = Graph.OneClass("APIAttribute")
    Original = Attribute.Fields["value"]
    assert isinstance(Original, str)
    Changed = "x" * len(Original)
    Document = OpenResearch(
        AlterScaleField(Source, Attribute.ObjectId, "value", Changed)
    )
    Records = CastValue(
        tuple[dict[str, object], ...], Document.metadata["fusion.api_attributes"]
    )
    assert len(Records) == 1 and Records[0]["value"] == Changed
    Factor = next(
        Value for Value in Document.parameters if Value.name == "scale_factor"
    )
    assert Factor.value.value == 2 and Document.bodies[0].topology.volume == 64000


# unknown saved schema versions in actual design or act streams cannot reuse the qualified baseline class meaning
@KRequiresCodec
@Pytest.mark.parametrize(
    "SegmentId,ClassGuid,Version",
    (
        (0, "D45FD6C4-161B-4240-BFAC-83A7C2C97A0C", 4),
        (1, "ABC8C0E3-50FB-4E8C-AFF3-116759A36073", 1),
    ),
)
def CheckScaleVer(SegmentId: int, ClassGuid: str, Version: int) -> None:
    Source = KNativeRoot / KNativeCases[0][0]
    Native = ReadDocument(Source.read_bytes())
    Segment = next(
        Value
        for Value in Native.Segments
        if Value.Metadata.Header.SegmentId == SegmentId
    )
    Classes = tuple(
        (
            Replace(Value, SchemaVersion=Version)
            if Value.ClassGuid.upper() == ClassGuid
            else Value
        )
        for Value in Segment.Metadata.Classes
    )
    Payload = WriteMetaWire(Replace(Segment.Metadata, Classes=Classes))
    Prefix = "FusionDesignSegmentType1" if SegmentId == 0 else "FusionACTSegmentType1"
    with ZipFile(Source) as Archive:
        Names = tuple(
            NameValue
            for NameValue in Archive.namelist()
            if NameValue.endswith("MetaStream.dat") and Prefix in NameValue
        )
    assert len(Names) == 1
    Stream = ReplaceMember(Source, Names[0], Payload)
    with Pytest.raises(ValueError):
        _ = OpenResearch(Stream)
