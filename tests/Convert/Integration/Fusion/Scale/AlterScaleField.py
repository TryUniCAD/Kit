from io import BytesIO as ByteStream
from pathlib import Path as FilePath
from zipfile import ZipFile

from convert.Formats.Fusion.DesignZip import KDesignPrefix
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from tests.Convert.Api.Fusion.Native.ChangeNative import ChangeField


# resized typed contradictions need regenerated matching metadata while every unrelated member remains byte identical to the original archive
def AlterScaleField(
    Source: FilePath, ObjectId: int, FieldName: str, Value: KEntityValue
) -> ByteStream:
    Native = ReadDocument(Source.read_bytes())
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
    Changed = ChangeField(Native, ObjectId, FieldName, Value)
    Segment = next(
        Entry for Entry in Changed.Segments if Entry.Metadata.Header.SegmentId == 0
    )
    Emitted = EmitDocSegment(Segment)
    Replacements = {
        KDesignPrefix + "BulkStream.dat": Emitted.BulkData,
        KDesignPrefix + "MetaStream.dat": Emitted.Metadata,
    }
    Stream = ByteStream()
    with ZipFile(Source) as Original, ZipFile(Stream, "w") as Mutated:
        assert Replacements.keys() <= set(Original.namelist())
        for NameValue in Original.namelist():
            Mutated.writestr(
                NameValue, Replacements.get(NameValue, Original.read(NameValue))
            )
    _ = Stream.seek(0)
    with ZipFile(Source) as Original, ZipFile(Stream) as Mutated:
        assert Mutated.namelist() == Original.namelist()
        assert all(
            Mutated.read(NameValue) == Original.read(NameValue)
            for NameValue in Original.namelist()
            if NameValue not in Replacements
        )
    _ = Stream.seek(0)
    return Stream
