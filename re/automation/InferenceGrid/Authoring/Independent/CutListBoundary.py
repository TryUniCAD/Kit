# SPDX-License-Identifier: MIT
"""Trace only the inherited cut-list operations and stop before the unverified XML override."""

from hashlib import sha256

import ClassIdentity as identity
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

NAME = "moCutListFolder_c"
STOP = "CutListBoundary.unresolved_xml_override"
XML = "CutListBoundary.shared_xml"
TAIL = "CutListBoundary.unresolved_folder_tail"


def diagnose_boundary(raw, manager, baseline, walk):
    starts = []

    def trace(context, reader, node):
        if node.ClassValue.NameValue == NAME:
            start = reader.Cursor.GetOffset()
            if (starts or node.ClassValue.SchemaValue != 1 or context.VersionValue != 19000
                    or start != baseline.stop["offset"]):
                raise ValueError("cut-list identity or payload position changed")
            starts.append(start)
            hooks = {
                (NAME, 0x4B8): "moConcept_c.SerializeLWData",
                (NAME, 0x4C0): "moConcept_c.SerializeResolvedData",
                (NAME, 0x3F8): True,
                (NAME, 0x3E8): XML,
            }
            layouts = {
                NAME: (NativeField("Base", "moFolder_c"), NativeField("Base", TAIL)),
                XML: (NativeField("Base", "moFeature_c.SerializeXmlData"), NativeField("Base", STOP)),
            }
            if (NAME in context.SchemasValue or hooks.keys() & context.VirtualValue.keys()
                    or (layouts.keys() | {STOP, TAIL}) & context.LayoutsValue.keys()):
                raise ValueError("cut-list profile changed")
            context.SchemasValue = {**context.SchemasValue, NAME: (1,)}
            context.VirtualValue = {**context.VirtualValue, **hooks}
            context.LayoutsValue = {**context.LayoutsValue, **layouts}
        return identity.ReadBodyMut(context, reader, node)

    replay = walk(raw, manager, trial_body=trace)
    stop = replay.stop or {}
    if (len(starts) != 1 or stop.get("root") != baseline.stop["root"]
            or stop.get("reason") != "unsupported SOLIDWORKS body schema " + STOP
            or not starts[0] <= stop["offset"] <= len(replay.data)):
        raise ValueError("unverified cut-list XML boundary")
    return dict(status="diagnostic_only", stream_sha256=sha256(replay.data).hexdigest(),
                root=stop["root"], payload=starts[0], xml_override=stop["offset"],
                native_acceptance="not_established")
