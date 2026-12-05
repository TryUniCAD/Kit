from json import loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue

from convert.Formats.Fusion.DocumentCodec.Model.ParsedSegment import ParsedSegment


# graph labels require typed schemas so matching identities cannot conceal opaque entity data
def DesignNames(Segment: ParsedSegment) -> dict[str, str]:
    if Segment.Metadata.Header.SegmentId != 0:
        return {}
    Names = CastValue(
        dict[str, list[object]],
        LoadJson(FilePath(__file__).with_suffix(".json").read_bytes()),
    )
    Result: dict[str, str] = {}
    for Entry in Segment.Metadata.Classes:
        ClassGuid = Entry.ClassGuid.upper()
        NameRow = Names.get(ClassGuid)
        if NameRow and NameRow[1:] == [
            Entry.SchemaVersion,
            Entry.BaseGuid.upper(),
            Entry.ClassSpace,
        ]:
            Schemas = tuple(
                Schema
                for Schema in Segment.Profile.Classes
                if Schema.ClassGuid.upper() == ClassGuid
                and Schema.SchemaVersion == Entry.SchemaVersion
            )
            if (
                len(Schemas) == 1
                and not Schemas[0].IsOpaque
                and not Schemas[0].IsValue
                and Schemas[0].BaseGuid.upper() == Entry.BaseGuid.upper()
            ):
                Result[ClassGuid] = str(NameRow[0])
    return Result
