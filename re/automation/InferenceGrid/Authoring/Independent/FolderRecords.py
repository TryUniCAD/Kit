# SPDX-License-Identifier: MIT
"""Say whether a folder record stores anything beyond what an unused folder stores.

Import this only after the pinned reader is on the path.
"""
from collections.abc import Mapping
from functools import lru_cache
from types import SimpleNamespace

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Resolved.ReadResolvedMut import ReadResolvedMut
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KitResolvedStream

CONFIG = 'Contents/Config-0'
FEATURES = CONFIG + '-ResolvedFeatures'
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


@lru_cache(maxsize=2)
def read(raw):
    """Keep every feature node that the typed walk reached. A node it left unfinished lacks fields, which record() reports."""
    return read_source(raw)


def read_source(raw, *, diagnostics=None):
    archive = SldprtArchive.from_bytes(raw)
    if archive.format_version != 4 or ContainerMo(archive.streams) != 19000 or KitResolvedStream in archive.streams:
        raise ValueError('unsupported archive generation')
    data = archive.require('Contents/CMgr')
    try:
        manager = ReadCmgrMut(data, 19000)
    except BodyUnsupported as error:
        if diagnostics is not None:
            observe_manager(data, str(error), diagnostics)
        raise
    saved = manager.RootValue.FieldsValue['f658'] == 1
    config = ReadConfigMut(archive.require(CONFIG), 19000, ReadHeaderGraph(archive.require(CONFIG + '-ModelHeader'), 19000), ReadSource=saved)
    part = SimpleNamespace(found={}, stop=None)
    nodes = [(CONFIG, node) for node in reached(config.RootValue)]
    try:
        ReadResolvedMut(archive.require(FEATURES), 19000, config.MapValue, MakeLinkContext(config, manager), ReadSource=saved,
                        ObserveBody=lambda _, node: nodes.append((FEATURES, node)))
    except BodyUnsupported as error:
        part.stop = str(error)
    for stream, node in nodes:
        if owned(node):
            part.found.setdefault(node.FieldsValue['f08'], []).append((stream, node))
    return part


def observe_manager(data, reason, diagnostics):
    from hashlib import sha256
    from struct import error as StructError

    appearance = reason == 'unsupported SOLIDWORKS body class moCompSolidBody_c schema 1'
    if not appearance and reason != 'unsupported SOLIDWORKS body class moSMAndFPFeatIdPair schema 1':
        return
    result = dict(status='held', manager_sha256=sha256(data).hexdigest(), native_acceptance='not_established')
    try:
        from ManagerPairReplay import manager
        graph, pairs = manager(data, appearance)
        if appearance:
            result['appearance'] = graph.appearance
        result.update(status='diagnostic_only', manager_end=len(data), pairs=pairs)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, ImportError, RuntimeError,
            StructError, OverflowError, OSError) as error:
        result['reason'] = ' '.join(str(error)[:240].split()) or type(error).__name__
    diagnostics['manager_pair'] = result


def record(part, native_id):
    found = part.found.get(native_id, [])
    if len(found) != 1:
        raise ValueError(f'native object {native_id} has {len(found)} records in the typed walk' + (f'; the walk stopped at: {part.stop}' if part.stop else ''))
    (stream, node), = found
    name = label(node)
    stored = {path: value for path, value in leaves({k: v for k, v in node.FieldsValue.items() if k not in STAMPS | {'f08', 'f18'}})}
    unused = UNUSED.get((node.ClassValue.NameValue, name))
    basis = unused if unused is not None else FEATURE
    return SimpleNamespace(
        name=name, native_class=node.ClassValue.NameValue, stream=stream, start=node.StartOffset, known=unused is not None,
        carried={path: stored.get(path, 'absent') for path in sorted(basis.keys() | stored.keys())
                 if path not in stored or path not in basis or stored[path] != basis[path]})
