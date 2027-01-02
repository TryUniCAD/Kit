# SPDX-License-Identifier: MIT
"""Trace inherited cut-list operations separately and stop before the derived payload."""

from hashlib import sha256
from struct import unpack_from
from types import FunctionType

from convert.adapters.solidworks.Archive.Bodies.Reading.ReadSchemaMut import ReadSchemaMut

import ClassIdentity as identity
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.ReadNativeScalar import ReadScalarMut

NAME = "moCutListFolder_c"
STOP = "CutListBoundary.unresolved_xml_override"
XML = "CutListBoundary.shared_xml"
TAIL = "CutListBoundary.unresolved_folder_tail"


def probe_atom_word(data, cursor, conditions, root, payload, checkpoints):
    start = cursor.GetOffset()
    if (type(conditions) is not int or conditions != 0
            or (root, payload, start) != (2097, 2203, 2376)
            or checkpoints != [("xml_entry", 2368), ("xml_return", 2368),
                               ("derived_stop", 2376)]
            or cursor.BytesValue is not data):
        return dict(status="held", offset=start, reason="atom-body-folder profile changed")
    if cursor.GetRemaining() < 4:
        return dict(status="held", offset=start, reason="truncated atom-body-folder first scalar")
    probe = BinaryReader(data, start, start + 4)
    value = ReadScalarMut(probe, "i32")
    return dict(status="diagnostic_only", member="+0x374", reader_alias="f37c",
                start=start, end=probe.GetOffset(), value=value,
                stop=dict(offset=probe.GetOffset(), reason="atom-body-folder first scalar only"))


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
    xml_end = stop["offset"]
    owner = []
    checkpoints = []
    tail_profile = []
    folder = (NativeField("Base", "moFeature_c"), NativeField("Scalar", "f360", "i32"),
              NativeField("Scalar", "f370", "i32"))

    def read_schema(frame, name):
        if name == XML:
            checkpoints.append(("xml_entry", frame.ReaderValue.Cursor.GetOffset()))
            ReadSchemaMut(frame, name)
            checkpoints.append(("xml_return", frame.ReaderValue.Cursor.GetOffset()))
        elif name == TAIL:
            cursor = frame.ReaderValue.Cursor
            tail_profile.append((BinaryReader(cursor.BytesValue, cursor.GetOffset(), cursor.GetEnd()),
                                 frame.ContextValue.FlagsValue.get("conditions", 0)))
            checkpoints.append(("derived_stop", cursor.GetOffset()))
            ReadSchemaMut(frame, name)
            raise RuntimeError("unresolved cut-list payload unexpectedly entered")
        else:
            ReadSchemaMut(frame, name)

    traced = FunctionType(identity.ReadBodyMut.__code__,
                          dict(identity.ReadBodyMut.__globals__, ReadSchemaMut=read_schema),
                          argdefs=identity.ReadBodyMut.__defaults__)
    traced.__kwdefaults__ = identity.ReadBodyMut.__kwdefaults__

    def trace_folder(context, reader, node):
        if node.ClassValue.NameValue != NAME:
            return identity.ReadBodyMut(context, reader, node)
        start = reader.Cursor.GetOffset()
        hooks = {(NAME, 0x4B8): "moConcept_c.SerializeLWData",
                 (NAME, 0x4C0): "moConcept_c.SerializeResolvedData",
                 (NAME, 0x3F8): True, (NAME, 0x3E8): XML}
        mode = manager.RootValue.FieldsValue['f658']
        flags = context.FlagsValue
        tag = identity.ReadTag(reader.Cursor.BytesValue, node.StartOffset)
        xml_rule = NativeField('Branch', '', BodyValue=(NativeField('Text', 'f200'),),
                               ModeValue='Condition', MaskValue=0x180a1)
        if (type(mode) is not int or mode not in (0, 1)
                or any(flags.get(key) != value for key, value in
                       (('model_compressed_stream', 1), ('model_is_part', 1),
                        ('cmgr_f658', mode), ('resolved_saved_layout', mode)))
                or context.PartRootValue.ClassValue.NameValue != 'moPart_c'
                or tag.kind != identity.KDefinitionKind or tag.class_name != NAME or tag.schema != 1
                or node.StartOffset + tag.size != start
                or context.LayoutsValue.get('moFeature_c.SerializeXmlData') != (xml_rule,)
                or owner or node.ClassValue.SchemaValue != 1 or context.VersionValue != 19000
                or start != starts[0] or NAME in context.SchemasValue
                or hooks.keys() & context.VirtualValue.keys()
                or {NAME, XML, STOP, TAIL} & context.LayoutsValue.keys()
                or context.LayoutsValue.get("moFolder_c") != folder
                or reader.MapValue.EntryMap[node.IndexValue].EntryValue is not node):
            raise ValueError("cut-list folder profile or owner changed")
        owner.append(node)
        context.SchemasValue = {**context.SchemasValue, NAME: (1,)}
        context.VirtualValue = {**context.VirtualValue, **hooks}
        context.LayoutsValue = {**context.LayoutsValue,
                                NAME: (NativeField("Base", "moFolder_c"), NativeField("Base", TAIL)),
                                XML: (NativeField("Base", "moFeature_c.SerializeXmlData"),)}
        traced(context, reader, node)
        raise RuntimeError("cut-list body returned without mandatory stop")

    extended = walk(raw, manager, trial_body=trace_folder)
    final = extended.stop or {}
    if (len(owner) != 1 or extended.data != replay.data or len(extended.roots) != len(replay.roots)
            or final.get("root") != stop["root"]
            or final.get("reason") != "unsupported SOLIDWORKS body schema " + TAIL
            or len(tail_profile) != 1 or len(checkpoints) != 3 or checkpoints[0][0] != "xml_entry"
            or not starts[0] <= checkpoints[0][1] <= xml_end
            or checkpoints[1:] != [("xml_return", xml_end), ("derived_stop", xml_end + 8)]
            or final.get("offset") != xml_end + 8 or final["offset"] > len(extended.data)
            or owner[0].EndOffset is not None):
        raise ValueError("unverified cut-list folder boundary")
    fields = []
    for index, name in enumerate(("f360", "f370")):
        start = xml_end + index * 4
        value = owner[0].FieldsValue[name]
        if type(value) is not int or value != unpack_from("<i", extended.data, start)[0]:
            raise ValueError("cut-list folder scalar differs from wire")
        fields.append(dict(name=name, start=start, end=start + 4, value=value))
    cursor, conditions = tail_profile[0]
    atom_word = probe_atom_word(extended.data, cursor, conditions, stop["root"], starts[0], checkpoints)
    return dict(status="diagnostic_only", stream_sha256=sha256(replay.data).hexdigest(),
                root=stop["root"], payload=starts[0], xml_override=xml_end,
                folder_fields=fields, derived_stop=final, atom_body_folder_first_word=atom_word,
                native_acceptance="not_established")
