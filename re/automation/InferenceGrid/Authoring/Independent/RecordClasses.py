# SPDX-License-Identifier: MIT
"""Say which native classes one feature record holds, holds nowhere, or cannot be shown to hold.

Import this only after the pinned reader is on the path. ClassIdentity.py is hashed into every ranking and into retained
rules, so the wider walk lives here instead of changing that file.
"""
from functools import lru_cache, partial
import re
from types import SimpleNamespace

import ClassIdentity as Identity
from convert.adapters.solidworks.Archive.Config.MakeConfigCtx import MakeConfigCtx
from convert.adapters.solidworks.Archive.Config.ReadCfgBodyMut import ReadCfgBodyMut
from convert.adapters.solidworks.Archive.Maps.MapSnapshot import MapSnapshot

READ_ERRORS = (ValueError, TypeError, KeyError, IndexError, AttributeError, Identity.StructError, OverflowError)
DEFINITION = re.compile(rb'\xff\xff(..)(..)([A-Za-z_][A-Za-z0-9_]*)', re.S)
PRESENT, ABSENT, UNKNOWN = 'present', 'absent', 'unknown'


def definitions(data):
    """Map each class to the offset and schema of its only definition tag."""
    found = {}
    for match in DEFINITION.finditer(data):
        size = int.from_bytes(match[2], 'little')
        if 3 <= size <= len(match[3]):
            found.setdefault(match[3][:size].decode(), (match.start(), int.from_bytes(match[1], 'little'), 6 + size))
    return found


def configuration(archive, base, manager=None, *, setup=None):
    """Read the inherited map as far as the reader can. A later reference to a missing entry stops the walk."""
    if setup is None:
        setup = {}
    setup['stage'] = 'header'
    header = Identity.ReadHeaderGraph(archive.require(Identity.CONFIG + '-ModelHeader'), 19000)
    setup['stage'] = 'configuration'
    reader = Identity.GraphReader(Identity.BinaryReader(archive.require(Identity.CONFIG)), Identity.ArchiveMaps(1),
                                  partial(ReadCfgBodyMut, MakeConfigCtx(19000, header, None)))
    stop = None
    try:
        Identity.ReadNodeMut(reader)
        if reader.MapValue.CounterValue != base:
            raise ValueError('inherited map counter differs from the feature stream')
    except READ_ERRORS as error:
        stop = str(error)
        setup['configuration_error'] = type(error).__name__
    setup.update(stage='part_root', configuration_stop=stop, configuration_counter=reader.MapValue.CounterValue,
                 configuration_offset=reader.Cursor.GetOffset())
    entries = tuple(e for e in reader.MapValue.EntryMap.values() if e.IndexValue < base)
    root, = [e.EntryValue for e in entries if getattr(getattr(e.EntryValue, 'ClassValue', None), 'NameValue', None) == 'moPart_c']
    if manager is None:
        setup['stage'] = 'manager'
        manager = Identity.ReadCmgrMut(archive.require('Contents/CMgr'), 19000)
    setup['stage'] = 'link'
    link = Identity.MakeLinkContext(SimpleNamespace(VersionValue=19000, RootValue=root), manager)
    setup['stage'] = 'snapshot'
    return MapSnapshot(base, entries), link, stop


@lru_cache(maxsize=2)
def read(raw):
    """Walk the typed roots of the feature stream and keep everything the walk established before it stopped."""
    part = _walk(raw)
    reason = (part.stop or {}).get('reason')
    appearance = reason == 'no typed walk: unsupported SOLIDWORKS body class moCompSolidBody_c schema 1'
    if appearance or reason == 'no typed walk: unsupported SOLIDWORKS body class moSMAndFPFeatIdPair schema 1':
        try:
            from ManagerPairReplay import diagnose
            part.stop['manager_pair'] = diagnose(raw, _walk, appearance)
        except (*READ_ERRORS, ImportError, RuntimeError) as error:
            part.stop['manager_pair'] = dict(status='held', reason=str(error)[:240])
    return part


def _walk(raw, manager=None, *, trial_body=None):
    archive = Identity.SldprtArchive.from_bytes(raw)
    data = archive.require(Identity.STREAM)
    part = SimpleNamespace(data=data, model=Identity.NativePartModel(archive, None), defined=definitions(data),
                           inherited=definitions(archive.require(Identity.CONFIG)), base=None, index={}, roots=[], configuration_stop=None, configuration_trial=None, stop=None)
    if (archive.format_version != 4 or Identity.ContainerMo(archive.streams) != 19000
            or Identity.KitResolvedStream in archive.streams):
        part.stop = dict(reason='unsupported archive generation', root=None, offset=None)
        return part
    cursor = Identity.BinaryReader(data)
    base = cursor.ReadUnsigned(4)
    setup = dict(expected_counter=base)
    try:
        snapshot, link, part.configuration_stop = configuration(archive, base, manager, setup=setup)
        if manager is not None and part.configuration_stop == 'unsupported SOLIDWORKS body class moLengthParameter_c schema 1':
            try:
                from ConfigLengthReplay import diagnose
                part.configuration_trial = diagnose(archive, base)
            except (*READ_ERRORS, ImportError, RuntimeError) as error:
                part.configuration_trial = dict(status='held', reason=str(error)[:240])
        setup['stage'] = 'resolved_context'
        context = Identity.MakeResolvedCtx(19000, snapshot, link, None, ReadSource=link['cmgr_f658'] == 1)
        setup['stage'] = 'resolved_count'
        count, cursor.OffsetValue = Identity.ReadCount(data, cursor.OffsetValue)
    except READ_ERRORS as error:
        setup['error'] = type(error).__name__
        part.stop = dict(reason='no typed walk: ' + str(error), root=None, offset=None, setup=setup)
        return part
    part.base = base
    reader = Identity.GraphReader(cursor, Identity.ArchiveMaps(base, snapshot), partial(trial_body or Identity.ReadBodyMut, context))
    starts = {f.native_offset for f in part.model.features if f.native_stream == Identity.STREAM}
    for _ in range(Identity.NormalizeCount(count, '')):
        start = cursor.OffsetValue
        try:
            tag = Identity.ReadTag(data, start)
            if tag.kind == Identity.KDefinitionKind and start + tag.size in starts:
                # A class takes the next map slot, so its own tag fixes its index even when its body is unsupported.
                part.index[tag.class_name] = reader.MapValue.CounterValue
            node = Identity.ReadNodeMut(reader)
        except READ_ERRORS as error:
            part.stop = dict(reason=str(error), root=start, offset=cursor.OffsetValue)
            break
        if start + tag.size in starts:
            part.roots.append((start + tag.size, cursor.OffsetValue, node))
        for index, entry in reader.MapValue.EntryMap.items():
            if isinstance(entry.EntryValue, Identity.RuntimeClass):
                part.index.setdefault(entry.EntryValue.NameValue, index)
    return part


def record(part, native_id):
    """Bound one feature record without the tag of the record that follows it."""
    owners = [f for f in part.model.features if f.object_id == native_id and f.native_stream == Identity.STREAM]
    if len(owners) != 1:
        raise ValueError(f'native object {native_id} has {len(owners)} records in the feature stream')
    owner, = owners
    end = owner.native_end
    if end < len(part.data):
        end = next((at for at, _, size in part.defined.values() if at + size == end), end - 2)
    # Offsets inside a record are counted after its name, because the name length differs between parts.
    label = b'\xff\xfe\xff' + bytes([len(owner.name)]) + owner.name.encode('utf-16-le') if len(owner.name) < 255 else b''
    if not label or part.data[owner.native_offset + 2:owner.native_offset + 2 + len(label)] != label:
        raise ValueError(f'native object {native_id} does not start with its name')
    return SimpleNamespace(part=part, name=owner.name, id=native_id, start=owner.native_offset, end=end,
                           body=owner.native_offset + 2 + len(label), reader_class=owner.class_name or None,
                           dimensions=[(d.name, d.kind) for d in owner.dimensions])


def status(found, name):
    """Decide whether a record holds a class. A class whose map index is unread stays unknown."""
    part = found.part
    at = part.defined.get(name, (None,))[0]
    if at is not None and found.start <= at < found.end:
        return PRESENT
    index = part.index.get(name)
    if (at is None or at >= found.end) and name not in part.inherited:
        return ABSENT
    if index is None or index >= 0x7fff:
        return UNKNOWN
    if (0x8000 | index).to_bytes(2, 'little') not in part.data[found.start:found.end]:
        return ABSENT
    return PRESENT if any(node.ClassValue.NameValue == name for node in nested(found)) else UNKNOWN


def nested(found):
    """List the typed objects inside a record that the reader consumed completely."""
    waiting = [node for start, _, node in found.part.roots if start == found.start]
    seen = {id(node) for node in waiting}
    while waiting:
        for value in walk_values(waiting.pop().FieldsValue):
            if id(value) not in seen and found.start <= value.StartOffset < found.end:
                seen.add(id(value))
                waiting.append(value)
                yield value


def walk_values(value):
    if hasattr(value, 'FieldsValue') and hasattr(value, 'StartOffset'):
        yield value
    elif isinstance(value, dict) or hasattr(value, 'items'):
        for item in value.values():
            yield from walk_values(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from walk_values(item)


def class_at(found, offset):
    """Name the class whose tag starts at a record offset, by its definition or by a map index the walk established."""
    part, position = found.part, found.body + offset
    if position >= found.end:
        return None
    for name, (at, _, _) in part.defined.items():
        if at == position:
            return name
    try:
        tag = Identity.ReadTag(part.data, position)
    except READ_ERRORS:
        return None
    if tag.kind != Identity.KClassRefKind:
        return None
    return next((name for name, index in part.index.items() if index == tag.index), None)


def field_at(found, offset):
    """Name the reader field that owns the object at a record offset, when the reader consumed the record."""
    for start, _, node in found.part.roots:
        if start == found.start:
            for name, value in node.FieldsValue.items():
                if getattr(value, 'StartOffset', None) == found.body + offset:
                    return node.ClassValue.NameValue + '.' + str(name)
    return None


def own_class(found):
    """Recover the class of the record itself from the tag directly before it."""
    part = found.part
    for name, (at, schema, size) in part.defined.items():
        if at + size == found.start:
            return dict(native_class=name, schema=schema, tag='definition', tag_offset=at, map_index=part.index.get(name), defined_at=at)
    at = found.start - 2
    tag = Identity.ReadTag(part.data, at)
    result = dict(native_class=None, schema=None, tag=tag.kind, tag_offset=at, map_index=getattr(tag, 'index', None), defined_at=None)
    if tag.kind != Identity.KClassRefKind or tag.size != 2:
        return dict(result, reason='the two bytes before the record are not a class reference')
    names = [name for name, index in part.index.items() if index == tag.index]
    if len(names) != 1:
        return dict(result, reason=f'map index {tag.index} was not read before the typed walk stopped')
    name, = names
    if name not in part.defined or part.defined[name][0] >= at:
        return dict(result, reason=f'the definition of map index {tag.index} does not precede the record')
    defined_at, schema, _ = part.defined[name]
    return dict(result, native_class=name, schema=schema, defined_at=defined_at)
