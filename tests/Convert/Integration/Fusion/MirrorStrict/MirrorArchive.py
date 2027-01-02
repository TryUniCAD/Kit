from io import BytesIO as ByteStream
from pathlib import Path as FilePath
from zipfile import ZipFile

from convert.Formats.Fusion.DesignZip import KDesignPrefix
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from tests.Convert.Api.Fusion.Native.ChangeNative import ChangeField

# original vendor archives remain exposed controls rather than unused qualification holdouts
KMirrorCases = (
    (
        "MirrorBodyBaseline.f3d",
        "63866b3ba016bb612483fc0dfe801d08e06fb1bdaaed732b0f8f9f43de2c339c",
    ),
    (
        "MirrorBodyEditSeedWidthMm.f3d",
        "39e7cf71addbc593a9b2bd0df8672d82fb5ca019de86e9ff12e5cebc396ad768",
    ),
)

# all cases are existing committed research controls rather than proprietary customer inputs or synthesized positive fixtures
KMirrorRoot = (
    FilePath(__file__).resolve().parents[5]
    / "re/CadCampaign20261204/FusionNative/Inputs"
)


# complete typed field contradictions regenerate matching archive indexes and preserve every unrelated member of the actual vendor saved input
def ChangeMirrFile(
    Source: FilePath, Edits: tuple[tuple[int, str, KEntityValue], ...]
) -> ByteStream:
    Native = ReadDocument(Source.read_bytes())
    for ObjectId, FieldName, Value in Edits:
        assert (
            sum(
                Field.FieldName == FieldName
                for Segment in Native.Segments
                if Segment.Metadata.Header.SegmentId == 0
                for Record in Segment.Records
                if Record.ObjectId == ObjectId
                for Group in Record.Groups
                for Field in Group.Fields
            )
            == 1
        )
        Native = ChangeField(Native, ObjectId, FieldName, Value)
    Segment = next(
        Value for Value in Native.Segments if Value.Metadata.Header.SegmentId == 0
    )
    Emitted = EmitDocSegment(Segment)
    Changes = {
        KDesignPrefix + "BulkStream.dat": Emitted.BulkData,
        KDesignPrefix + "MetaStream.dat": Emitted.Metadata,
    }
    Output = ByteStream()
    with ZipFile(Source) as Original, ZipFile(Output, "w") as Mutated:
        for NameValue in Original.namelist():
            Mutated.writestr(
                NameValue, Changes.get(NameValue, Original.read(NameValue))
            )
    _ = Output.seek(0)
    with ZipFile(Source) as Original, ZipFile(Output) as Mutated:
        assert Original.namelist() == Mutated.namelist()
        assert all(
            Original.read(NameValue) == Mutated.read(NameValue)
            for NameValue in Original.namelist()
            if NameValue not in Changes
        )
    _ = Output.seek(0)
    return Output
