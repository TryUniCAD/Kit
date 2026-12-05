from dataclasses import replace as Replace
from hashlib import sha256 as ShaDigest

import pytest as Pytest

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Offsets.ProjectOffset import ProjectOffset
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.SketchAttrib import (
    SketchAttrib,
)
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TagAttrib import TagAttrib
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PointNode import PointNode
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.EmitGeometry import EmitGeometry
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from interchange.Records.RecordSource import CadSource
from tests.Convert.Api.Fusion.MoveNative.MoveArchive import ReplaceMember
from tests.Convert.Integration.Fusion.Offset.OffsetArchiveTests import KOffsetSource


# changed auxiliary topology remains a real typed snapshot so rejection exercises ownership geometry and coverage across the archive boundary
@Pytest.mark.parametrize("CaseIndex", range(8))
def CheckOffsetSnap(CaseIndex: int) -> None:
    Native = ReadDocument(KOffsetSource.read_bytes())
    Snapshot = Native.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState)
    Payload = EmitGeometry(AlterOffsetSnap(Snapshot, CaseIndex))
    Stream = ReplaceMember(
        KOffsetSource, "FusionAssetName[Active]/" + Native.Snapshots[0].Name, Payload
    )
    Changed = ReadDocument(Stream.getvalue())
    with Pytest.raises(ValueError):
        _ = ProjectOffset(
            Changed,
            CadSource("fusion", "", ShaDigest(Stream.getvalue()).hexdigest()),
            BuildGraph(Changed),
        )


# each case changes one actual snapshot claim while leaving every unrelated vendor archive member intact
def AlterOffsetSnap(Snapshot: GeometryState, CaseIndex: int) -> GeometryState:
    Entities = list(Snapshot.Entities)
    if CaseIndex == 0:
        Value = Entities[43]
        assert isinstance(Value, PointNode)
        Entities[43] = Replace(Value, PositionCm=(0.1, 2.0, 1.0))
    elif CaseIndex == 1:
        Value = Entities[8]
        assert isinstance(Value, PlaneNode)
        Entities[8] = Replace(Value, Normal=(0.0, 0.0, -1.0))
    elif CaseIndex in (2, 3):
        Value = Entities[5]
        assert isinstance(Value, TagAttrib)
        Entities[5] = (
            Replace(Value, Groups=(FeatureTag("9", (301,), 0, 0),))
            if CaseIndex == 2
            else Replace(Value, Links=Replace(Value.Links, OwnerRef=21))
        )
    elif CaseIndex == 4:
        Index = next(
            Index
            for Index, Value in enumerate(Entities)
            if isinstance(Value, SketchAttrib)
        )
        Value = Entities[Index]
        assert isinstance(Value, SketchAttrib)
        Entities[Index] = Replace(
            Value, SourceLink=Replace(Value.SourceLink, PrimaryId=999)
        )
    elif CaseIndex == 5:
        Entities.append(Entities[43])
    elif CaseIndex == 6:
        Value = Entities[20]
        assert isinstance(Value, BodyNode)
        Entities[20] = Replace(Value, FirstLump=9)
    else:
        Value = Entities[1]
        assert isinstance(Value, FaceNode)
        Entities[1] = Replace(Value, DoubleSided=True, Contained=False)
    return Replace(Snapshot, Entities=tuple(Entities))
