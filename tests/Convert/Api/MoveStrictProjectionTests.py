from hashlib import sha256 as ShaDigest
from dataclasses import replace as Replace
from zipfile import ZipFile
from typing import cast as CastValue
from pathlib import Path as FilePath

import pytest as Pytest

from convert import write_document as WriteDocument
from convert.adapters.registry.RegistryErrors import NotFoundError
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Moves.ProjectMove import ProjectMove
from convert.adapters.Fusion.State.DecodeState import DecodeState
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.SegmentCodec.Metadata.WriteMetaWire import WriteMetaWire
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Move.FeatureBoundMove import BoundMove
from interchange.Features.Move.MoveValues import GetMoveValues
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordSource import CadSource
from tests.Convert.Api.ApiFusionAssemblyTests import KRequiresCodec
from tests.Convert.Api.Fusion.MoveNative.MoveArchive import (
    ChangeField,
    ReplaceMember,
    KMoveCases,
    KMoveRoot,
)


# a complete genuine native baseline must project live semantics while retaining all native state and writer refusal
@KRequiresCodec
def CheckStrictMove(TmpPath: FilePath) -> None:
    Source = KMoveRoot / KMoveCases[0][0]
    Payload = Source.read_bytes()
    Model = ReadDocument(Payload)
    Document = ProjectMove(
        Model,
        CadSource("fusion.f3d", str(Source), ShaDigest(Payload).hexdigest()),
        BuildGraph(Model),
    )
    Feature = Document.feature_timeline[-1]
    assert isinstance(Feature.definition, BoundMove)
    assert len(Document.feature_timeline) == 3 and len(Document.parameters) == 8
    assert len(Document.sketches[0].constraints) == 3
    assert Document.sketches[0].attributes["fusion.underconstrained"] is True
    assert GetMoveValues(
        Feature,
        Feature.definition,
        {Value.id: Value for Value in Document.parameters},
        {Value.id: Value for Value in Document.selections},
    ) == SpaceVector(10, 0, 0)
    assert Document.bodies[0].final_feature_id == Feature.id
    assert Document.metadata["fusion.read_only"] is True
    assert (
        DecodeState(
            CastValue(dict[str, object], Document.metadata["fusion.native_state"])[
                "model"
            ]
        )
        == Model
    )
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


# a saved edit retains its original uninterpreted act tail and must not enter the strict profile
@KRequiresCodec
def CheckEditSlack() -> None:
    Source = KMoveRoot / KMoveCases[1][0]
    Model = ReadDocument(Source.read_bytes())
    assert any(Value.BulkSlack for Value in Model.Segments)
    Before = tuple(Value.BulkSlack for Value in Model.Segments)
    with Pytest.raises(ValueError, match="unqualified bulk stream slack"):
        _ = ProjectMove(
            Model,
            CadSource("fusion.f3d", str(Source), KMoveCases[1][1]),
            BuildGraph(Model),
        )
    assert tuple(Value.BulkSlack for Value in Model.Segments) == Before


# genuine archive faults in controls owners native dependencies and cache roles must refuse the complete projection
@KRequiresCodec
@Pytest.mark.parametrize(
    "ObjectId,FieldName,Value",
    (
        (312, "moveMethodType", 1),
        (312, "moveDirectionType", 0),
        (312, "translateY", LocalRef(319)),
        (302, "rOwnFeature", LocalRef(304)),
        (373, "cachedEntityId", 999),
        (308, "isActive", False),
        (314, "statusType", 1),
        (304, "startModelHS", 8),
        (
            304,
            "childNodes",
            ValueSeries(
                (
                    LocalRef(305),
                    LocalRef(308),
                    LocalRef(312),
                    LocalRef(319),
                    LocalRef(322),
                    LocalRef(322),
                )
            ),
        ),
    ),
)
def CheckMoveFault(ObjectId: int, FieldName: str, Value: KEntityValue) -> None:
    Stream = ChangeField(KMoveRoot / KMoveCases[0][0], ObjectId, FieldName, Value)
    Model = ReadDocument(Stream.getvalue())
    with Pytest.raises(ValueError):
        _ = ProjectMove(
            Model,
            CadSource("fusion.f3d", "", ShaDigest(Stream.getvalue()).hexdigest()),
            BuildGraph(Model),
        )


# real archive metadata with an unknown saved version cannot borrow an existing named class projection
@KRequiresCodec
@Pytest.mark.parametrize(
    "SegmentId,ClassGuid,Version",
    (
        (0, "84E6245F-1CDC-4FB8-8048-163A85FAD3F0", 4),
        (1, "ABC8C0E3-50FB-4E8C-AFF3-116759A36073", 1),
    ),
)
def CheckMoveSchema(SegmentId: int, ClassGuid: str, Version: int) -> None:
    Source = KMoveRoot / KMoveCases[0][0]
    Model = ReadDocument(Source.read_bytes())
    Segment = next(
        Value
        for Value in Model.Segments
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
        Mutated = ReadDocument(Stream.getvalue())
        _ = ProjectMove(
            Mutated,
            CadSource("fusion.f3d", "", ShaDigest(Stream.getvalue()).hexdigest()),
            BuildGraph(Mutated),
        )
