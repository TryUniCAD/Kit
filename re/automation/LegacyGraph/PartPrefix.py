# SPDX-License-Identifier: MIT
"""Read only the corroborated generation-14000 part prefix, never a resolved graph."""
from hashlib import sha256
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderFields
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderClass
from convert.adapters.solidworks.Archive.Header.ReadHeaderWire import ReadWireFields
from convert.adapters.solidworks.Archive.Maps.ArchiveMaps import ArchiveMaps
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Reading.ReadNativeText import ReadTextMut
from convert.adapters.solidworks.Archive.Reading.ReadTypedNode import ReadTypedMut
from convert.adapters.solidworks.Container.Archive import ContainerMo


def ReadLegacyHeader(reader, node):
    if node.StartOffset != 0:
        ReadHeaderClass(reader, node)
        return
    if node.ClassValue != RuntimeClass("moHeader_c", 1):
        raise ValueError("unsupported legacy header schema")
    fields = node.FieldsValue
    for name, kind in KHeaderFields:
        if name == "bbox":
            break
        if name == "fec" or (name == "f40" and fields["f30"] is not None):
            continue
        fields.update(ReadWireFields(reader, ((name, kind),)))
    if reader.Cursor.GetRemaining() != 126 or reader.Cursor.TakeBytes(2) != b"\0\0":
        raise ValueError("unrecognized legacy header tail")
    fields["unresolved_tail"] = reader.Cursor.TakeBytes(124)


def Prefix(header, config):
    reader = GraphReader(BinaryReader(header), ArchiveMaps(1), ReadLegacyHeader)
    root = ReadTypedMut(reader, "moHeader_c")
    owner = root.FieldsValue["f38"]
    directory = root.FieldsValue["f30"]
    extra = directory.FieldsValue["items"] if directory is not None else ()
    if (owner is None or (directory is not None and len(extra) != 1)
            or any(item is None or item.ClassValue != RuntimeClass("moExtObject_c", 1)
                   or item is owner for item in extra)):
        raise ValueError("unsupported legacy directory")
    file = owner.FieldsValue["file"]
    if file.KindValue != 2 or not file.NameValue:
        raise ValueError("missing legacy part name")
    cursor = BinaryReader(config)
    if cursor.TakeBytes(14) != b"\xff\xff\x01\x00\x08\x00moPart_c":
        raise ValueError("invalid legacy part root")
    lead = cursor.TakeBytes(12)
    start = cursor.GetOffset()
    if cursor.TakeBytes(18) != b"\xff\xff\x01\x00\x0c\x00moNodeName_c":
        raise ValueError("invalid legacy name class")
    name = ReadTextMut(cursor)
    if not cursor.GetRemaining() or name != file.NameValue:
        raise ValueError("model header and configuration disagree")
    return dict(header_sha256=sha256(header).hexdigest(),
                config_sha256=sha256(config).hexdigest(),
                name_sha256=sha256(name.encode()).hexdigest(),
                direct_candidates=1 + len(extra),
                name_start=start, name_end=cursor.GetOffset(),
                unresolved_header_tail=len(root.FieldsValue["unresolved_tail"]),
                unresolved_part_lead=len(lead), unresolved_config_tail=cursor.GetRemaining(),
                resolved_map_established=False)


def Observe(archive):
    if ContainerMo(archive.streams) != 14000:
        raise ValueError("requires generation 14000")
    headers = [k for k in archive.streams if k.startswith("Contents/Config-") and k.endswith("-ModelHeader")]
    if len(headers) != 1:
        raise ValueError("ambiguous legacy configuration")
    stream = headers[0].removesuffix("-ModelHeader")
    slot = stream.removeprefix("Contents/Config-")
    if not slot.isascii() or not slot.isdecimal():
        raise ValueError("invalid legacy configuration slot")
    return dict(stream=stream, **Prefix(archive.require(headers[0]), archive.require(stream)))
