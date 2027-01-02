import ast
import hashlib
from functools import lru_cache
from pathlib import Path


IMPORT_CACHE = {}


FORMATS = {
    'solidworks': ('convert/adapters/solidworks',),
    'fusion': ('convert/adapters/Fusion', 'convert/Formats/Fusion'),
}


@lru_cache(maxsize=16384)
def imports(raw):
    tree = ast.parse(raw)
    aliases = {'TYPE_CHECKING'}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == 'typing':
            aliases.update(alias.asname or alias.name for alias in node.names if alias.name == 'TYPE_CHECKING')
    pending, result = [tree], []
    while pending:
        node = pending.pop()
        if isinstance(node, ast.If) and isinstance(node.test, ast.Name) and node.test.id in aliases:
            pending.extend(node.orelse)
            continue
        if isinstance(node, ast.Import):
            result.append((0, None, tuple(alias.name for alias in node.names)))
        elif isinstance(node, ast.ImportFrom):
            result.append((node.level, node.module or '', tuple(alias.name for alias in node.names)))
        pending.extend(ast.iter_child_nodes(node))
    return tuple(result)


def dependencies(path, source, raw):
    package = list(path.relative_to(source).parts[:-1])
    names = []
    for level, module, symbols in imports(raw):
        if module is None:
            names.extend(symbols)
        else:
            base = package[:len(package) - level + 1] if level else []
            if module:
                base += module.split('.')
            names.append('.'.join(base))
            names.extend('.'.join([*base, symbol]) for symbol in symbols)
    return names


def reader_sources(root, application):
    root = Path(root).resolve(strict=True)
    source = root / 'src'
    inventory = set(source.rglob('*.py'))
    inventory_pin = hashlib.sha256('\n'.join(sorted(str(path.relative_to(source)) for path in inventory)).encode()).digest()
    resources = {}
    owned = ('interchange', 'convert/adapters/base')
    paths = {path for name in owned for path in (source / name).rglob('*')
             if path.suffix in {'.py', '.json', '.xz'}}
    paths.update(path for name in FORMATS[application] for path in (source / name).rglob('*')
                 if path.suffix in {'.json', '.xz'})
    entry = {'solidworks': 'convert/adapters/solidworks/Core/Adapter.py',
             'fusion': 'convert/adapters/Fusion/Adapter.py'}[application]
    paths.add(source / entry)
    pending = list(paths)
    parsed = {}
    while pending:
        path = pending.pop()
        if path in parsed or path.suffix != '.py':
            continue
        raw = path.read_bytes()
        parsed[path] = raw
        key = (str(source), str(path), hashlib.sha256(raw).digest(), inventory_pin)
        candidates = IMPORT_CACHE.get(key)
        if candidates is None:
            found = set()
            for name in dependencies(path, source, raw):
                parts = name.split('.')
                if parts[0] not in {'convert', 'interchange'}:
                    continue
                options = [source.joinpath(*parts).with_suffix('.py')]
                options += [source.joinpath(*parts[:index], '__init__.py') for index in range(1,len(parts)+1)]
                found.update(candidate for candidate in options if candidate in inventory)
            candidates = tuple(sorted(found))
            if len(IMPORT_CACHE) >= 16384:
                IMPORT_CACHE.pop(next(iter(IMPORT_CACHE)))
            IMPORT_CACHE[key] = candidates
        for candidate in candidates:
            if candidate not in paths:
                paths.add(candidate)
                pending.append(candidate)
                if candidate.parent not in resources:
                    resources[candidate.parent] = tuple(resource for resource in candidate.parent.iterdir()
                             if resource.suffix in {".json", ".xz"})
                paths.update(resources[candidate.parent])
    hashes = {}
    checked = set()
    for path in sorted(paths):
        if path.parent not in checked:
            if path.parent.resolve(strict=True) != path.parent:
                raise ValueError("reader dependency directory is redirected")
            checked.add(path.parent)
        if path.is_symlink() or not path.is_file():
            raise ValueError('reader dependency must be an unredirected regular file')
        before = path.stat()
        raw = path.read_bytes()
        if path in parsed and raw != parsed[path]:
            raise ValueError('reader dependency changed after import discovery')
        after = path.stat()
        if (before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
                after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise ValueError('reader dependency changed during hashing')
        hashes[path.relative_to(root).as_posix()] = hashlib.sha256(raw).hexdigest()
    if not hashes:
        raise ValueError('reader dependency inventory is empty')
    return hashes


def research_sources(root, entries):
    source = Path(root).resolve(strict=True) / 're/automation'
    pending = [source / name for name in entries]
    result = {}
    while pending:
        path = pending.pop()
        if path in result:
            continue
        if path.is_symlink() or path.resolve(strict=True) != path:
            raise ValueError('research dependency must be an unredirected regular file')
        raw = path.read_bytes()
        result[path] = raw
        for name in dependencies(path, source, raw):
            parts = name.split('.')
            candidates = [source.joinpath(*parts).with_suffix('.py')]
            candidates += [source.joinpath(*parts[:index], '__init__.py') for index in range(1,len(parts)+1)]
            pending.extend(candidate for candidate in candidates if candidate.is_file() and candidate not in result)
    hashes = {}
    for path, raw in sorted(result.items()):
        if path.read_bytes() != raw:
            raise ValueError('research dependency changed during hashing')
        hashes[path.relative_to(source).as_posix()] = hashlib.sha256(raw).hexdigest()
    return hashes
