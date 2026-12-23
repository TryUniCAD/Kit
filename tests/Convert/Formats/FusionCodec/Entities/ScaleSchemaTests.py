from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath

from pytest import raises as ExpectError
from pytest import mark as TestMarks

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.Formats.Fusion.BodyInputs.ScaleControls import KScaleGuid, ReadScaleData
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from interchange.Features.FeatureBoundScale import BoundScale
from tests.Convert.Api.ApiFusionAssemblyTests import KRequiresCodec
from tests.Convert.Formats.FusionCodec.Entities.ScaleInputsCases import (
    KNewScaleInputs,
    KScaleInputs,
)
from tests.Convert.Formats.FusionCodec.Features.ForgeFeature import ForgeFeature
from tests.Convert.FusionRead import OpenResearch

# saved inputs must resolve independently from the process working directory
KRootPath = FilePath(__file__).resolve().parents[5]


# named scale graph admission must consume every own field and reconstruct every complete native segment
@KRequiresCodec
@TestMarks.parametrize("FileName,Checksum", KScaleInputs)
def CheckScaleClass(FileName: str, Checksum: str) -> None:
    Payload = (KRootPath / FileName).read_bytes()
    assert HashBytes(Payload).hexdigest() == Checksum
    ModelValue = ReadDocument(Payload)
    Container, Indexes = ReadIndexed(Payload)
    ScaleNode = BuildGraph(ModelValue).OneClass("DcScaleFeature")
    assert BuildGraph(ModelValue).HasBase(ScaleNode, "DcBodyFeature")
    for Segment, Original in zip(ModelValue.Segments, Container.Streams, strict=True):
        Rebuilt = EmitDocSegment(Segment)
        assert Rebuilt.Metadata == Original.Metadata
        assert Rebuilt.BulkData == Original.BulkData
    IndexValue = next(
        Value
        for Value in Indexes
        if Value.Metadata.Header.SegmentId == ScaleNode.SegmentId
    )
    assert (
        next(
            Value.SchemaVersion
            for Value in IndexValue.Metadata.Classes
            if Value.ClassGuid.upper() == KScaleGuid
        )
        == 3
    )
    Owners = {Value.ObjectId: Value for Value in IndexValue.Spans if Value.IsPrimary}
    BulkData = next(
        Value.BulkData
        for Value in Container.Streams
        if Value.SegmentId == ScaleNode.SegmentId
    )
    Legacy = ReadScaleData(BulkData, Owners, ScaleNode.ObjectId)
    Uniform = len(Legacy.FactorIds) == 1
    Expected = {
        "cacheScaleFactor": Legacy.CachedFactor,
        "refPoint": LocalRef(Legacy.CenterId),
        "scaleFactor": LocalRef(Legacy.FactorIds[0]) if Uniform else None,
        "scaled": True,
        "sketchTrackingRef": ValueSeries(()),
        "uniformScaling": Uniform,
        "xScaleFactor": None if Uniform else LocalRef(Legacy.FactorIds[0]),
        "yScaleFactor": None if Uniform else LocalRef(Legacy.FactorIds[1]),
        "zScaleFactor": None if Uniform else LocalRef(Legacy.FactorIds[2]),
    }
    OwnGroup = next(
        Group for Group in ScaleNode.Groups if Group.ClassGuid.upper() == KScaleGuid
    )
    assert {Field.FieldName: Field.Value for Field in OwnGroup.Fields} == Expected
    assert all(Group.Opaque is None for Group in ScaleNode.Groups)
    if FileName == KNewScaleInputs[0][0]:
        assert isinstance(
            OpenResearch(Payload, StrictMode=True).feature_timeline[-1].definition,
            BoundScale,
        )
    else:
        with ExpectError(ValueError):
            _ = OpenResearch(Payload, StrictMode=True)


# an unobserved saved class version must remain opaque and cannot enter the qualified named scale graph
@KRequiresCodec
@TestMarks.parametrize("FileName,Checksum", KScaleInputs[:2])
def CheckScaleVer(FileName: str, Checksum: str) -> None:
    Source = KRootPath / FileName
    assert HashBytes(Source.read_bytes()).hexdigest() == Checksum
    Payload = ForgeFeature(Source, KScaleGuid, ShiftSchema=True)
    ModelValue = ReadDocument(Payload)
    Groups = tuple(
        Group
        for Segment in ModelValue.Segments
        for Record in Segment.Records
        for Group in Record.Groups
        if Group.ClassGuid.upper() == KScaleGuid
    )
    assert len(Groups) == 1 and not Groups[0].Fields and Groups[0].Opaque is not None
    with ExpectError(ValueError):
        _ = BuildGraph(ModelValue)
    with ExpectError(ValueError):
        _ = OpenResearch(Payload, StrictMode=True)


# appended data in a genuine saved scale record cannot be hidden behind its known class name
@KRequiresCodec
@TestMarks.parametrize("FileName,Checksum", KScaleInputs[:2])
def CheckScaleTail(FileName: str, Checksum: str) -> None:
    Source = KRootPath / FileName
    assert HashBytes(Source.read_bytes()).hexdigest() == Checksum
    with ExpectError(
        ValueError, match="Unexplained trailing Fusion entity payload bytes"
    ):
        _ = ReadDocument(ForgeFeature(Source, KScaleGuid))
