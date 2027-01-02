from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.NativeFileRef import NativeFileRef
from convert.adapters.solidworks.Archive.Header.NativeHeader import NativeHeader
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.SheetInventory.ModelPathKey import (
    KPathLetters,
    ModelPathKey,
)


# the drawing owns a separate file list and its own entry cannot supply an external part
def PartDirectory(Payload: bytes) -> dict[str, NativeFileRef]:
    Fields = ReadHeaderGraph(Payload, KHeaderVersion).FieldsValue
    Header = Fields.get("header")
    Directory = Fields.get("directory")
    if (
        not isinstance(Header, NativeHeader)
        or Header.SelfFile.KindValue != 4
        or not Header.SelfFile.NameValue.strip()
        or Header.SelfFile.ConfigValue
        or not isinstance(Directory, ArchiveNode)
        or Directory.ClassValue != RuntimeClass("moExtObjectList_c", 1)
        or not Header.ModelFiles
    ):
        raise ValueError("drawing requires a native external model directory")
    Result: dict[str, NativeFileRef] = {}
    for Entry in Header.ModelFiles:
        KeyValue = ModelPathKey(Entry.PathValue)
        if (
            Entry.KindValue != 2
            or Entry.ConfigValue
            or PureWindowsPath(KeyValue).stem != Entry.NameValue.translate(KPathLetters)
            or KeyValue in Result
        ):
            raise ValueError("drawing requires unique external part identities")
        Result[KeyValue] = Entry
    return Result
