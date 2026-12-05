from io import BytesIO as ByteStream
from pathlib import Path as FilePath
from zipfile import ZipFile

from convert.Formats.Fusion.DesignZip import KDesignPrefix
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from tests.Convert.Api.Fusion.Native.ChangeNative import ChangeField

# genuine unchanged controls retain their independent native api parameters and exact original archive identities
KHoleCases = (
    (
        "HoleBaseline.f3d",
        "d091f4ef8ba41ab4627997944644107745c3f41f74dddb1e369a4b45983e9b34",
        0.6000000000000001,
        0.5,
    ),
    (
        "HoleSimpleEditDiameterMm.f3d",
        "1f97a8c87bca91bd48a3c03958d70567fbe0dc815fcb1f8f91dfe43844318a53",
        0.8,
        0.5,
    ),
    (
        "HoleSimpleEditHoleDepthMm.f3d",
        "a71ce30083400210cb7530fc92c8e54a25cb877008a1e9bf45c93a8182487b68",
        0.6000000000000001,
        0.525,
    ),
)

# all cases are existing committed research controls rather than proprietary customer inputs or synthesized positive fixtures
KHoleRoot = (
    FilePath(__file__).resolve().parents[5]
    / "re/CadCampaign20261204/FusionNative/Inputs"
)


# complete typed field contradictions regenerate matching archive indexes and preserve every unrelated member of the actual vendor saved input
def ChangeHoleFile(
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
