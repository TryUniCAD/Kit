# SPDX-License-Identifier: MIT
"""Bounded Config-0 map replay, retained as diagnostic evidence only."""
from functools import partial
from hashlib import sha256

import ClassIdentity as identity
from convert.adapters.solidworks.Archive.Config.MakeConfigCtx import MakeConfigCtx
from convert.adapters.solidworks.Archive.Config.ReadCfgBodyMut import ReadCfgBodyMut
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedLayouts import KResolvedLayouts
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedSchemas import KResolvedSchemas
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedVirtuals import KResolvedVirtuals


def diagnose(archive, base):
    data = archive.require(identity.CONFIG)
    header = identity.ReadHeaderGraph(archive.require(identity.CONFIG + '-ModelHeader'), 19000)
    context = MakeConfigCtx(19000, header, None)
    additions = (
        (context.LayoutsValue, KResolvedLayouts, ('dm.moDoubleParameter_c.FUN_4c177fe0', 'dm.moParameter_c.FUN_4c17a330', 'moLengthParameter_c', 'moNode_c')),
        (context.SchemasValue, KResolvedSchemas, ('moLengthParameter_c',)),
        (context.VirtualValue, KResolvedVirtuals, (('moLengthParameter_c', 1208), ('moLengthParameter_c', 1216))),
    )
    mappings = []
    for original, source, keys in additions:
        if any(key in original or key not in source for key in keys):
            raise ValueError('configuration replay profile differs')
        mappings.append(dict(original) | {key: source[key] for key in keys})
    context.LayoutsValue, context.SchemasValue, context.VirtualValue = mappings
    reader = identity.GraphReader(identity.BinaryReader(data), identity.ArchiveMaps(1), partial(ReadCfgBodyMut, context))
    stop = None
    try:
        identity.ReadNodeMut(reader)
        if reader.Cursor.GetRemaining() != 0:
            raise ValueError('trailing configuration bytes')
        if reader.MapValue.CounterValue != base:
            raise ValueError('inherited map counter differs from the feature stream')
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, identity.StructError, OverflowError) as error:
        stop = str(error)
    entries = reader.MapValue.EntryMap
    nodes = []
    for slot, entry in entries.items():
        obj = entry.EntryValue
        cls = getattr(obj, 'ClassValue', None)
        if getattr(cls, 'NameValue', None) == 'moLengthParameter_c':
            target = getattr(obj, 'FieldsValue', {}).get('f18')
            target_slots = [i for i, e in entries.items() if e.EntryValue is target] if target is not None else []
            nodes.append(dict(slot=slot, schema=getattr(cls, 'SchemaValue', None),
                              start=getattr(obj, 'StartOffset', None), end=getattr(obj, 'EndOffset', None),
                              f18_slots=target_slots))
    return dict(status='diagnostic_only', config_sha256=sha256(data).hexdigest(),
                counter=reader.MapValue.CounterValue, expected_counter=base,
                cursor=reader.Cursor.GetOffset(), remaining=reader.Cursor.GetRemaining(),
                length_parameters=nodes, next_stop=stop, native_acceptance='not_established')
