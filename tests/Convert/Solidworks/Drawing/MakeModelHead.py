from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Construction.Files.MakeFileHandle import (
    MakeFileHandle,
)
from convert.adapters.solidworks.Archive.Header.HeaderFields import (
    KExtLeadFields,
    KExtTailFields,
    KHeaderFields,
    KHeaderScalars,
    KHeaderVersion,
    KSharedFields,
)
from convert.adapters.solidworks.Archive.Header.NativeFileRef import NativeFileRef
from convert.adapters.solidworks.Archive.Header.WriteHeaderGraph import WriteHeadGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Strings.CStringValue import CStringValue


# independent handles let the reference tests vary file names and paths without requiring real files
def MakeLinkNode(Entry: NativeFileRef) -> ArchiveNode:
    Shared: dict[str, object] = {
        Field: CStringValue("", True) if WireKind == "text" else 0
        for Field, WireKind in KSharedFields
    }
    Shared["h18"] = MakeFileHandle(Entry.PathValue)
    Shared["h10"] = MakeFileHandle(Entry.NameValue)
    Shared["f20"] = Entry.KindValue
    Fields: dict[str, object] = {
        Field: 0 for Field, _ in KExtLeadFields + KExtTailFields
    }
    Fields["shared"] = Shared
    Fields["refcfg"] = {"f08": CStringValue(Entry.ConfigValue, True), "f10": 0}
    return ArchiveNode(RuntimeClass("moExtObject_c", 1), Fields)


# a separate drawing owner keeps empty directories and duplicate model entries independent of the sheet indexes
def MakeModelHead(
    ModelPath: str = r"C:\Models\poly5a.SLDPRT",
    FileKind: int = 2,
    SelfKind: int = 4,
    ModelName: str = "poly5a",
    ConfigName: str = "",
    Copies: int = 1,
    OtherPath: str | None = None,
) -> bytes:
    if type(Copies) is not int or not 0 <= Copies <= 2:
        raise ValueError(
            "drawing cases require zero to two copies of the primary model"
        )
    Owner = NativeFileRef("", "SheetProbe", SelfKind, "")
    Model = NativeFileRef(ModelPath, ModelName, FileKind, ConfigName)
    Items = tuple(MakeLinkNode(Model) for _ in range(Copies))
    if OtherPath is not None:
        Other = NativeFileRef(OtherPath, PureWindowsPath(OtherPath).stem, 2, "")
        Items += (MakeLinkNode(Other),)
    Fields: dict[str, object] = {
        Field: 0 if WireKind in KHeaderScalars else None
        for Field, WireKind in KHeaderFields
    }
    Fields["f30"] = ArchiveNode(RuntimeClass("moExtObjectList_c", 1), {"items": Items})
    Fields["f38"] = MakeLinkNode(Owner)
    return WriteHeadGraph(
        ArchiveNode(RuntimeClass("moHeader_c", 1), Fields), KHeaderVersion
    )
