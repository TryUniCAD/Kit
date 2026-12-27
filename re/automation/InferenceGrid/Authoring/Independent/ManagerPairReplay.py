# SPDX-License-Identifier: MIT
"""Replay an unsupported sheet-metal manager pair for diagnostics only."""
from functools import partial
from hashlib import sha256
from struct import unpack_from
from types import SimpleNamespace


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def manager(data, appearance=False):
    import ClassIdentity as identity
    from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField
    from convert.adapters.solidworks.Archive.Cmgr.MakeCmgrContext import MakeCmgrContext

    context = MakeCmgrContext(19000, None)
    name = 'moSMAndFPFeatIdPair'
    check(name not in context.LayoutsValue and name not in context.SchemasValue, 'pair already registered')
    fields = ('f08', 'f0c', 'f10')
    context.LayoutsValue = {**context.LayoutsValue, name: tuple(NativeField('Scalar', key, 'i32') for key in fields)}
    context.SchemasValue = {**context.SchemasValue, name: (1,)}
    if appearance:
        from ManagerAppearance import extend, inspect_row
        extend(context)
    cursor = identity.BinaryReader(data)
    reader = identity.GraphReader(cursor, identity.ArchiveMaps(1), partial(identity.ReadBodyMut, context))
    root = identity.ReadNodeMut(reader)
    check(root.ClassValue == identity.RuntimeClass('moConfigurationMgr_c', 1)
          and root.StartOffset == 0 and root.EndOffset == len(data) and cursor.GetRemaining() == 0,
          'incomplete manager')
    pairs = []
    for row in root.FieldsValue['f660']:
        obj = row['o']
        check(obj.ClassValue == identity.RuntimeClass(name, 1)
              and reader.MapValue.EntryMap[obj.IndexValue].EntryValue is obj, 'unexpected pair owner')
        start, end = obj.StartOffset, obj.EndOffset
        tag = identity.ReadTag(data, start)
        check(start + tag.size + 12 == end and end <= len(data), 'pair boundary differs')
        values = tuple(obj.FieldsValue[key] for key in fields)
        check(values == unpack_from('<iii', data, end - 12) and row['key'] == values[0],
              'pair words or row key differ')
        pairs.append(dict(key=row['key'], slot=obj.IndexValue, start=start, end=end, words=list(values)))
    slots = {i for i, entry in reader.MapValue.EntryMap.items()
             if getattr(entry.EntryValue, 'ClassValue', None) == identity.RuntimeClass(name, 1)}
    check(pairs and len(pairs) == len(slots) and slots == {p['slot'] for p in pairs}, 'unbound or repeated pair')
    graph = SimpleNamespace(VersionValue=19000, RootValue=root)
    if appearance:
        graph.appearance = inspect_row(data, reader.MapValue.EntryMap)
    return graph, pairs


def diagnose(raw, walk, appearance=False):
    import ClassIdentity as identity

    archive = identity.SldprtArchive.from_bytes(raw)
    check(archive.format_version == 4 and identity.ContainerMo(archive.streams) == 19000
          and identity.KitResolvedStream not in archive.streams, 'unsupported generation')
    data = archive.require('Contents/CMgr')
    graph, pairs = manager(data, appearance)
    trial = walk(raw, graph)
    evidence = dict(status='diagnostic_only', source_sha256=sha256(raw).hexdigest(),
                manager_sha256=sha256(data).hexdigest(), manager_end=len(data), pairs=pairs,
                completed_roots=len(trial.roots), configuration_stop=trial.configuration_stop,
                configuration_trial=trial.configuration_trial,
                next_stop=trial.stop, native_acceptance='not_established')

    if appearance:
        evidence['appearance'] = graph.appearance

    if (trial.stop or {}).get('reason') == 'unsupported SOLIDWORKS body class moCutListFolder_c schema 1':
        try:
            from CutListBoundary import diagnose_boundary
            evidence['cut_list_boundary'] = diagnose_boundary(raw, graph, trial, walk)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError, ImportError, RuntimeError,
                identity.StructError, OverflowError) as error:
            evidence['cut_list_boundary'] = dict(status='held', reason=str(error)[:240])
    return evidence
