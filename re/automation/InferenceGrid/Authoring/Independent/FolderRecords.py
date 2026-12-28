# SPDX-License-Identifier: MIT
"""Say whether a folder record stores anything beyond what an unused folder stores.

Import this only after the pinned reader is on the path.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache
from types import SimpleNamespace

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Bodies.ReadBodyMut import ReadBodyMut
from convert.adapters.solidworks.Archive.Bodies.Reading.ReadSectionMut import ReadSectionMut
from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Resolved.ReadResolvedMut import ReadResolvedMut
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KitResolvedStream

CONFIG = 'Contents/Config-0'
FEATURES = CONFIG + '-ResolvedFeatures'
MANAGER = 'Contents/CMgr'
HEADER = CONFIG + '-ModelHeader'
NOTES = 'moNotesAreaFtrFolder_c'
STAMPS = frozenset({'f1e0', 'f29c', 'f2a0', 'f2a4', 'f2b0', 'f2b4', 'f2b8', 'f2bc', 'f300', 'f301'})
FEATURE = {'f0c': 0, 'f1f4': 0, 'f1f8': '', 'f20': '', 'f208': 0, 'f258': None, 'f28': 1 << 30, 'f28c': 0, 'f298': 0, 'f2a8': 0,
           'f2ac': 370108, 'f2c': 0, 'f2c8.f00': 65535, 'f2c8.f02': 0, 'f2c8.f04': 3, 'f2c8.f08.f00': 4294967295,
           'f2c8.f08.f04': 65535, 'f2c8.f08.f08.f00': -1.0, 'f2c8.f08.f08.f06': -1, 'f2ec': 0, 'f2f0': None, 'f30c': -1,
           'f318': 0, 'f344': 1, 'f60.tail': 0, 'f78': None, 'f98': 2, 'fa8': 0, 'has_f1e8': 0, 'has_list68': 0, 'hidden': 0}
FOLDER = FEATURE | {'f60.list.n': 0, 'f60.list.items': (), 'f360': 1, 'f370': 0}
BODIES = FOLDER | {'f37c': 0, 'f380': 0, 'f388': None, 'f3d8': None}
UNUSED = {
    ('moCommentsFolder_c', 'Comments'): FOLDER | {'f360': 0},
    ('moFavoriteFolder_c', 'Favorites'): FOLDER | {'f3c8.n': 0, 'f3c8.items': (), 'f3e8.n': 0, 'f3e8.items': (), 'f408': 1},
    ('moHistoryFolder_c', 'History'): FOLDER | {'f3c8.n': 0, 'f3c8.items': ()},
    ('moSelectionSetFolder_c', 'Selection Sets'): FOLDER | {'f3c0.n': 0, 'f3c0.items': (), 'f3e0': 1},
    ('moSensorFolder_c', 'Sensors'): FOLDER,
    ('moDocsFolder_c', 'Design Binder'): FOLDER,
    ('moInkMarkupFolder_c', 'Markups'): FOLDER,
    ('moEqnFolder_c', 'Equations'): FOLDER,
    ('moSurfaceBodyFolder_c', 'Surface Bodies'): BODIES,
    ('moSolidBodyFolder_c', 'Solid Bodies'): BODIES,
    ('moMaterialFolder_c', 'Material <not specified>'): FOLDER | {'f378': '', 'flags380': 1 << 31},
    (NOTES, 'Notes'): FOLDER | {'f378': 1, 'f37c': 1, 'f388': (NOTES, 'Notes1___EndTag___'), 'f394': 0, 'f39c': 1},
    (NOTES, 'Notes1___EndTag___'): FOLDER | {'f378': 1, 'f37c': 0, 'f388': (NOTES, 'Notes'), 'f394': 0, 'f39c': 1},
    ('moDetailCabinet_c', 'Annotations'): FEATURE | {
        'f60.list.n': 2, 'f60.list.items[0].o': (NOTES, 'Notes'), 'f60.list.items[1].o': (NOTES, 'Notes1___EndTag___'), 'f35c': 0,
        'f368.n': 0, 'f368.items': (), 'f370': 1.0, 'f378': 1.0, 'f388.n': 0, 'f388.items': (), 'n3d8': 0, 'f3d8': (), 'f3f0': 0},
    ('moPrtExplViewManager_c', ''): FEATURE | {'f60.list.n': 0, 'f60.list.items': (), 'f358': None, 'f360': None, 'f368.n': 0,
                                                'f368.items': (), 'f398': 0.0, 'f3a0': -1, 'f3a4': -1},
}


def owned(node):
    return hasattr(node, 'FieldsValue') and {'f08', 'f18', 'f2ac', 'f344'} <= node.FieldsValue.keys()


def label(node):
    name = node.FieldsValue['f18']
    return '' if name is None else name.FieldsValue['f08']


def leaves(value, path=''):
    """Name every stored value by its reader field. A node is shown by its class and name, not opened."""
    if hasattr(value, 'FieldsValue'):
        yield path, (value.ClassValue.NameValue, label(value) if owned(value) else None)
    elif isinstance(value, Mapping):
        if not value:
            yield path, {}
        for key, child in value.items():
            yield from leaves(child, path + '.' + str(key) if path else str(key))
    elif isinstance(value, (list, tuple)) and value:
        for index, child in enumerate(value):
            yield from leaves(child, f'{path}[{index}]')
    else:
        yield path, () if isinstance(value, (list, tuple)) else value


def reached(value):
    pending, seen = [value], set()
    while pending:
        value = pending.pop()
        if hasattr(value, 'FieldsValue'):
            if id(value) in seen:
                continue
            seen.add(id(value))
            yield value
            value = value.FieldsValue
        if isinstance(value, Mapping):
            pending += value.values()
        elif isinstance(value, (list, tuple)):
            pending += value


@dataclass(frozen=True)
class ReadStop:
    stream: str
    reason: str
    profile: str | None
    cmgr_f658: int | None
    owner: str | None
    schema: int | None
    start: int | None
    offset: int | None

    def __str__(self):
        context = f'{self.stream}, profile={self.profile}, CMgr.f658={self.cmgr_f658}'
        if self.owner is not None:
            context += f', owner={self.owner} schema {self.schema}'
        if self.start is not None:
            context += f', owner_start={self.start}'
        if self.offset is not None:
            context += f', offset={self.offset}'
        return f'{context}: {self.reason}'


def describe_stop(error, stream, data, profile, cmgr_f658):
    owner = cursor = section = None
    trace = error.__traceback__
    while trace is not None:
        frame = trace.tb_frame
        local = frame.f_locals
        if frame.f_code is ReadBodyMut.__code__:
            owner = local['NodeValue']
            cursor = local['ReaderValue'].Cursor
        if frame.f_code is ReadSectionMut.__code__ and isinstance(local.get('Section'), BinaryReader):
            section = local['Section']
        trace = trace.tb_next
    # A section restores the outer cursor when it unwinds. Its retained cursor uses absolute member offsets.
    cursor = section if section is not None else cursor
    offset = None
    if cursor is not None and cursor.BytesValue is data and 0 <= cursor.OffsetValue <= cursor.GetEnd():
        offset = cursor.OffsetValue
    cls = owner.ClassValue if owner is not None else None
    start = owner.StartOffset if owner is not None else None
    if start is not None and (offset is None or not 0 <= start <= offset):
        start = None
    return ReadStop(stream, str(error), profile, cmgr_f658, getattr(cls, 'NameValue', None),
                    getattr(cls, 'SchemaValue', None), start, offset)


@lru_cache(maxsize=2)
def read(raw):
    """Keep feature nodes reached by the existing typed reader and record its first unsupported body."""
    archive = SldprtArchive.from_bytes(raw)
    generation = ContainerMo(archive.streams)
    if archive.format_version != 4 or generation != 19000 or KitResolvedStream in archive.streams:
        raise ValueError('unsupported archive generation')
    part = SimpleNamespace(found={}, stop=None)

    def walk(stream, reader, profile=None, cmgr_f658=None):
        data = archive.require(stream)
        try:
            return reader(data)
        except BodyUnsupported as error:
            part.stop = describe_stop(error, stream, data, profile, cmgr_f658)
            return None

    manager = walk(MANAGER, lambda data: ReadCmgrMut(data, generation))
    if manager is None:
        return part
    cmgr_f658 = manager.RootValue.FieldsValue['f658']
    if type(cmgr_f658) is not int:
        raise ValueError('SOLIDWORKS manager body mapping context is not an integer')
    saved = cmgr_f658 == 1
    profile = 'saved' if saved else 'ordinary'
    header = walk(HEADER, lambda data: ReadHeaderGraph(data, generation), None, cmgr_f658)
    if header is None:
        return part
    config = walk(CONFIG, lambda data: ReadConfigMut(data, generation, header, ReadSource=saved), profile, cmgr_f658)
    if config is None:
        return part

    nodes = [(CONFIG, node) for node in reached(config.RootValue)]
    link = MakeLinkContext(config, manager)

    def resolved(data):
        return ReadResolvedMut(data, generation, config.MapValue, link, ReadSource=saved,
                               ObserveBody=lambda _, node: nodes.append((FEATURES, node)))

    walk(FEATURES, resolved, profile, cmgr_f658)
    for stream, node in nodes:
        if owned(node):
            part.found.setdefault(node.FieldsValue['f08'], []).append((stream, node))
    return part


def record(part, native_id):
    found = part.found.get(native_id, [])
    stop = f'; the walk stopped at: {part.stop}' if part.stop is not None else ''
    if len(found) != 1:
        raise ValueError(f'native object {native_id} has {len(found)} records in the typed walk{stop}')
    (stream, node), = found
    if node.EndOffset is None:
        raise ValueError(f'native object {native_id} has an incomplete body in {stream}{stop}')
    name = label(node)
    stored = {path: value for path, value in leaves({k: v for k, v in node.FieldsValue.items() if k not in STAMPS | {'f08', 'f18'}})}
    unused = UNUSED.get((node.ClassValue.NameValue, name))
    basis = unused if unused is not None else FEATURE
    return SimpleNamespace(
        name=name, native_class=node.ClassValue.NameValue, stream=stream, start=node.StartOffset, known=unused is not None,
        carried={path: stored.get(path, 'absent') for path in sorted(basis.keys() | stored.keys())
                 if path not in stored or path not in basis or stored[path] != basis[path]})
