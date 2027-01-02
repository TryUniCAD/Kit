from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadLogItems import (
    ReadLogItems,
)
from convert.adapters.solidworks.Archive.Header.NativeHeader import NativeHeader
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the model header must bind the document and both feature creation events to their actual native owners
def CheckJoinHeader(
    Linked: NativeLink,
    Filename: str,
    First: ArchiveNode,
    Second: ArchiveNode,
    *Following: ArchiveNode,
) -> str:
    PartValue = RequireNative(Linked.ConfigValue.RootValue, "moPart_c")
    Fields = RequireNative(Linked.ConfigValue.HeaderValue, "moHeader_c").FieldsValue
    Header = Fields.get("header")
    NameValue = PureWindowsPath(Filename).stem
    if (
        not isinstance(Header, NativeHeader)
        or Header.ModelFiles
        or Header.SelfFile.PathValue != Filename
        or Header.SelfFile.NameValue != NameValue
        or Header.SelfFile.ConfigValue != "Default"
        or Header.SelfFile.KindValue != 2
        or ReadNativeName(PartValue) != NameValue
    ):
        raise ValueError("joined part header disagrees with its model identity")
    Events = ReadLogItems(Fields.get("f20"), "moLogs_c")
    for Owner, Event in zip(
        (PartValue, First, Second, *Following), Events, strict=True
    ):
        (Stamp,) = ReadLogItems(Event, "moStamp_c")
        if (
            FieldInt(Event.FieldsValue, "id") != NativeNodeId(Owner)
            or Event.FieldsValue.get("name") != ReadNativeName(Owner)
            or FieldInt(Stamp.FieldsValue, "f18") != FieldInt(Fields, "f70")
        ):
            raise ValueError("joined part creation history disagrees with its owners")
    return NameValue
