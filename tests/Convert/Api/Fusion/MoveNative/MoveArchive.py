from dataclasses import replace as Replace
from io import BytesIO as ByteStream
from pathlib import Path as FilePath
from struct import pack as PackValue
from zipfile import ZipFile

from convert.Formats.Fusion.DesignZip import KDesignPrefix
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.Moves.MoveAsmHistory import ReadMoveHist

# saved native controls are separate from synthetic malformed archive variants
KMoveRoot = (
    FilePath(__file__).resolve().parents[5]
    / "re/CadCampaign20261204/FusionNative/Inputs"
)

# hashes bind both independently saved files to their actual native api readback
KMoveCases = (
    (
        "MoveBodyBaseline.f3d",
        "652b84e01ce5a467a3bd865f47de1b731d0231b5a59d484c23beb7320a7c2bbd",
        10.0,
        9,
        10,
    ),
    (
        "MoveBodyEditDxMm.f3d",
        "fb8a71fce113f44bdc8e8a8f32e362d834ec24001ac3909bf1423478108f68e8",
        15.0,
        24,
        25,
    ),
)


# archive replacement changes only an explicitly selected component and preserves all other member bytes
def ReplaceMember(Source: FilePath, Member: str, DataValue: bytes) -> ByteStream:
    Stream = ByteStream()
    with ZipFile(Source) as Original, ZipFile(Stream, "w") as Mutated:
        assert Member in Original.namelist()
        for NameValue in Original.namelist():
            Mutated.writestr(
                NameValue,
                DataValue if NameValue == Member else Original.read(NameValue),
            )
    _ = Stream.seek(0)
    return Stream


# typed saved field edits exercise real document projection rather than an isolated control helper
def ChangeField(
    Source: FilePath, ObjectId: int, FieldName: str, Value: KEntityValue
) -> ByteStream:
    Native = ReadDocument(Source.read_bytes())
    Segment = next(
        Entry for Entry in Native.Segments if Entry.Metadata.Header.SegmentId == 0
    )
    Count = sum(
        Field.FieldName == FieldName
        for Record in Segment.Records
        if Record.ObjectId == ObjectId
        for Group in Record.Groups
        for Field in Group.Fields
    )
    assert Count == 1
    Records = tuple(
        (
            Replace(
                Record,
                Groups=tuple(
                    Replace(
                        Group,
                        Fields=tuple(
                            (
                                Replace(Field, Value=Value)
                                if Field.FieldName == FieldName
                                else Field
                            )
                            for Field in Group.Fields
                        ),
                    )
                    for Group in Record.Groups
                ),
            )
            if Record.ObjectId == ObjectId
            else Record
        )
        for Record in Segment.Records
    )
    Emitted = EmitDocSegment(Replace(Segment, Records=Records))
    with ZipFile(Source) as Archive:
        assert Emitted.Metadata == Archive.read(KDesignPrefix + "MetaStream.dat")
    return ReplaceMember(Source, KDesignPrefix + "BulkStream.dat", Emitted.BulkData)


# one corrupted nested name must fail despite an otherwise intact independently saved prism
def ChangeAsmTerm(
    Source: FilePath, StartState: int, EndState: int, ModeValue: str
) -> ByteStream:
    with ZipFile(Source) as Archive:
        Member = next(
            NameValue for NameValue in Archive.namelist() if NameValue.endswith(".smbh")
        )
        BlobData = Archive.read(Member)
    History = ReadMoveHist(BlobData, StartState, EndState)
    FaceValue = next(Value for Value in History.Initial.Records if Value.Name == "face")
    HeadId = FaceValue.Tokens[0][1]
    assert type(HeadId) is int
    ChildId = History.Records[HeadId].Tokens[0][1]
    assert type(ChildId) is int
    SiteValue = History.Locations[ChildId]
    RecordData = BlobData[SiteValue.StartOffset : SiteValue.EndOffset]
    if ModeValue == "mixed_identity":
        Original = (
            b"\x04" + PackValue("<i", 303) + b"\x04" + PackValue("<i", 0) + b"\x11"
        )
        Changed = (
            b"\x04" + PackValue("<i", 304) + b"\x04" + PackValue("<i", 0) + b"\x11"
        )
    else:
        OwnerId = History.Records[ChildId].Tokens[4][1]
        assert type(OwnerId) is int
        Original = b"\x0c" + PackValue("<i", OwnerId) + b"\x07"
        Changed = b"\x0c" + PackValue("<i", OwnerId + 1) + b"\x07"
    assert RecordData.count(Original) == 1
    Wrong = RecordData.replace(Original, Changed)
    return ReplaceMember(
        Source,
        Member,
        BlobData[: SiteValue.StartOffset] + Wrong + BlobData[SiteValue.EndOffset :],
    )


# a translated cache point must agree with the live parameters and every generated source corner
def ChangeAsmPoint(Source: FilePath, StartState: int, EndState: int) -> ByteStream:
    with ZipFile(Source) as Archive:
        Member = next(
            NameValue for NameValue in Archive.namelist() if NameValue.endswith(".smbh")
        )
        BlobData = Archive.read(Member)
    History = ReadMoveHist(BlobData, StartState, EndState)
    PointId = next(
        Index
        for Index, Value in enumerate(History.Initial.Records)
        if Value.Name == "point"
    )
    PointValue = History.Records[PointId].Tokens[3][1]
    assert isinstance(PointValue, tuple)
    PointCoords = tuple(float(Value) for Value in PointValue)
    SiteValue = History.Locations[PointId]
    RecordData = BlobData[SiteValue.StartOffset : SiteValue.EndOffset]
    Original = b"\x13" + PackValue("<3d", *PointCoords)
    Changed = b"\x13" + PackValue(
        "<3d", PointCoords[0] + 0.1, PointCoords[1], PointCoords[2]
    )
    assert RecordData.count(Original) == 1
    return ReplaceMember(
        Source,
        Member,
        BlobData[: SiteValue.StartOffset]
        + RecordData.replace(Original, Changed)
        + BlobData[SiteValue.EndOffset :],
    )
