import argparse
import ctypes
import errno
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from GapRecoveryRehearsal import absolute, hex_pin, parse, pin, private_directory, read_regular, run


def rename_exclusive(source, destination):
    if os.name == 'nt':
        os.rename(source, destination)
        return
    if sys.platform != 'linux':
        raise OSError(errno.ENOTSUP, 'exclusive backup publication is unavailable')
    try:
        renameat2 = ctypes.CDLL(None, use_errno=True).renameat2
    except AttributeError as error:
        raise OSError(errno.ENOTSUP, 'libc renameat2 is unavailable') from error
    renameat2.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    renameat2.restype = ctypes.c_int
    at_fdcwd = -100
    rename_noreplace = 1
    if renameat2(at_fdcwd, os.fsencode(source), at_fdcwd, os.fsencode(destination), rename_noreplace) != 0:
        error_number = ctypes.get_errno()
        raise OSError(error_number, os.strerror(error_number), source, None, destination)


def create(manifest_path, manifest_hash, live, destination):
    manifest_path = absolute(str(manifest_path))
    live = absolute(str(live)).resolve(strict=True)
    destination = absolute(str(destination))
    destination = destination.parent.resolve(strict=True) / destination.name
    if destination.exists() or destination.is_symlink():
        raise ValueError('destination already exists')
    if destination == live or destination.is_relative_to(live) or live.is_relative_to(destination):
        raise ValueError('destination overlaps live installation')
    if not hex_pin(manifest_hash):
        raise ValueError('manifest SHA-256 must be lowercase')
    raw = read_regular(manifest_path)
    if pin(raw) != manifest_hash:
        raise ValueError('manifest pin mismatch')
    manifest = parse(raw)
    rows = manifest['files']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 256:
        raise ValueError('invalid file count')
    sources = []
    names = {'manifest.json'}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'original', 'backup', 'sha256'}:
            raise ValueError('invalid file entry')
        name = Path(row['backup'])
        if (name.is_absolute() or len(name.parts) != 1 or name.name in ('.', '..')
                or name.name.casefold() in names or not hex_pin(row['sha256'])):
            raise ValueError('invalid or duplicate backup name or pin')
        names.add(name.name.casefold())
        source = absolute(row['original'])
        content = read_regular(source)
        if pin(content) != row['sha256']:
            raise ValueError(f'source pin mismatch: {source}')
        sources.append((source, name.name, content))
    temporary = Path(tempfile.mkdtemp(prefix='.gap-backup-', dir=destination.parent))
    try:
        backup = temporary / 'backup'
        private_directory(backup)
        (backup / 'Manifest.json').write_bytes(raw)
        for _, name, content in sources:
            (backup / name).write_bytes(content)
        run(backup / 'Manifest.json', manifest_hash, live, temporary / 'rehearsal')
        if read_regular(manifest_path) != raw:
            raise ValueError('manifest changed during backup')
        for source, name, content in sources:
            if read_regular(source) != content or read_regular(backup / name) != content:
                raise ValueError(f'source or backup changed during publication: {source}')
        if read_regular(backup / 'Manifest.json') != raw:
            raise ValueError('backup manifest changed during publication')
        rename_exclusive(backup, destination)
        try:
            if read_regular(manifest_path) != raw or read_regular(destination / 'Manifest.json') != raw:
                raise ValueError('manifest changed during publication')
            for source, name, content in sources:
                if read_regular(source) != content or read_regular(destination / name) != content:
                    raise ValueError(f'source or backup changed during publication: {source}')
        except (OSError, ValueError):
            shutil.rmtree(destination)
            raise
    finally:
        shutil.rmtree(temporary)
    return {'status': 'backup_created', 'manifest_sha256': manifest_hash, 'destination': str(destination)}


def main():
    parser = argparse.ArgumentParser(description='Create a pinned offline configuration backup', allow_abbrev=False)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--live-root', required=True, type=Path)
    parser.add_argument('--destination', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = create(args.manifest, args.manifest_sha256, args.live_root, args.destination)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as error:
        print(json.dumps({'status': 'blocked', 'error': str(error)}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
