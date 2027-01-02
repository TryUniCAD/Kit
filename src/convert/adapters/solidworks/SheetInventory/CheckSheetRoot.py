from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.ReadTypeDescMut import ReadTypeDescMut
from convert.adapters.solidworks.Archive.Tags.ReadTag import ReadTag
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KComponentTreeStream,
    PartLaneNames,
)

# the drawing document class follows the five native integers in the definition prefix
KDrawingClsid = bytes.fromhex("343da383c527ce11bfd400400513bb57")


# sheet keywords alone cannot distinguish a drawing from a model with conflicting metadata
def CheckSheetRoot(Archive: SldprtArchive) -> None:
    Names = Archive.Streams.keys()
    Versions = {
        Label.partition("/")[0] for Label in Names if Label.startswith("_MO_VERSION_")
    }
    if Archive.format_version != 4 or Versions != {"_MO_VERSION_19000"}:
        raise ValueError("drawing inspection requires archive version 19000")
    if not Archive.Require("_MO_VERSION_19000/History"):
        raise ValueError("drawing requires native history")
    if (
        KComponentTreeStream in Names
        or PartLaneNames(Names)
        or any(Label.startswith("Kit/") for Label in Names)
    ):
        raise ValueError("drawing contains competing document streams")
    DefinitionBounds(Archive.Require("Contents/Definition"))


# a record cannot consume the root descriptor or the reserved drawing trailer
def DefinitionBounds(Definition: bytes) -> tuple[int, int]:
    if Definition[20:36] != KDrawingClsid:
        raise ValueError("drawing document class is absent")
    ClassTag, Offset = ReadTag(Definition, 36)
    if ClassTag.KindValue != "NewClass":
        raise ValueError("drawing root must declare its class")
    Cursor = BinaryReader(Definition, Offset)
    Descriptor = ReadTypeDescMut(Cursor)
    if (Descriptor.NameValue, Descriptor.SchemaValue) != ("moDrawing_c", 1):
        raise ValueError("unsupported drawing root")
    if Cursor.GetRemaining() < 10 or Definition[-10:-8] != b"\xaf\x0d":
        raise ValueError("drawing definition has no supported trailer")
    return Cursor.GetOffset(), len(Definition) - 10
