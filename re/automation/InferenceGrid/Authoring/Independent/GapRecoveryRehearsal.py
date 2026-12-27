import argparse
import ctypes
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from GapRolloutPreflight import absolute, hex_pin, invalid_constant, unique

MAX_BYTES = 8 * 1024 * 1024


def read_regular(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise ValueError(f'not a bounded regular file: {path}')
    raw = path.read_bytes()
    if len(raw) > MAX_BYTES:
        raise ValueError(f'oversized file: {path}')
    return raw


def parse(raw):
    value = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique, parse_constant=invalid_constant)
    if not isinstance(value, dict):
        raise ValueError('JSON object required')
    return value


def pin(raw):
    return hashlib.sha256(raw).hexdigest()


def private_directory(path):
    if os.name != 'nt':
        path.mkdir(mode=0o700)
        return
    from ctypes import wintypes
    class SecurityAttributes(ctypes.Structure):
        _fields_ = [('length', wintypes.DWORD), ('descriptor', wintypes.LPVOID), ('inherit', wintypes.BOOL)]
    advapi = ctypes.WinDLL('advapi32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    convert = advapi.ConvertStringSecurityDescriptorToSecurityDescriptorW
    convert.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(wintypes.LPVOID), ctypes.POINTER(wintypes.DWORD)]
    convert.restype = wintypes.BOOL
    create = kernel.CreateDirectoryW
    create.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(SecurityAttributes)]
    create.restype = wintypes.BOOL
    kernel.LocalFree.argtypes = [wintypes.HLOCAL]
    descriptor = wintypes.LPVOID()
    if not convert('D:P(A;;FA;;;OW)', 1, ctypes.byref(descriptor), None):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        attrs = SecurityAttributes(ctypes.sizeof(SecurityAttributes), descriptor, False)
        if not create(str(path), ctypes.byref(attrs)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        kernel.LocalFree(descriptor)


def run(manifest_path, manifest_hash, live, destination):
    if not hex_pin(manifest_hash):
        raise ValueError('manifest SHA-256 must be lowercase')
    manifest_path = absolute(str(manifest_path))
    live = absolute(str(live)).resolve(strict=True)
    destination = absolute(str(destination))
    parent = destination.parent.resolve(strict=True)
    destination = parent / destination.name
    if destination == live or destination.is_relative_to(live) or live.is_relative_to(destination):
        raise ValueError('destination overlaps live installation')
    raw = read_regular(manifest_path)
    if pin(raw) != manifest_hash:
        raise ValueError('manifest pin mismatch')
    manifest = parse(raw)
    if set(manifest) not in ({'supervisor', 'files'}, {'supervisor', 'files', 'registry_binding'}) or not isinstance(manifest['files'], list):
        raise ValueError('invalid manifest')
    rows = manifest['files']
    if not 1 <= len(rows) <= 256:
        raise ValueError('invalid file count')
    backup = manifest_path.parent.resolve(strict=True)
    if destination == backup or destination.is_relative_to(backup) or backup.is_relative_to(destination):
        raise ValueError('destination overlaps backup')
    files = {}
    backup_names = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'original', 'backup', 'sha256'}:
            raise ValueError('invalid file entry')
        original = absolute(row['original']).resolve()
        relative = Path(row['backup'])
        if relative.is_absolute() or len(relative.parts) != 1 or relative.name in ('.', '..'):
            raise ValueError('backup file must be a simple filename')
        if relative.name.casefold() in backup_names or relative.name.casefold() == manifest_path.name.casefold():
            raise ValueError('duplicate or reserved backup filename')
        backup_names.add(relative.name.casefold())
        source = backup / relative
        if source.resolve(strict=True).parent != backup or not hex_pin(row['sha256']):
            raise ValueError('invalid backup path or pin')
        content = read_regular(source)
        if pin(content) != row['sha256'] or original in files:
            raise ValueError('duplicate original or backup pin mismatch')
        files[original] = (content, parse(content))
    supervisor = absolute(manifest['supervisor']).resolve()
    if supervisor != live / 'Guard' / 'SupervisorConfig.json' or supervisor not in files:
        raise ValueError('supervisor binding differs from live installation')
    cfg = files[supervisor][1]
    if (not hex_pin(cfg.get('revision'), 40) or not hex_pin(cfg.get('snapshot'))
            or absolute(cfg['output']).resolve() != live / 'Output'):
        raise ValueError('invalid supervisor revision, snapshot or output')
    expected = {supervisor}
    def child(path, expected_pin):
        path = absolute(str(path)).resolve()
        if path not in files or not hex_pin(expected_pin) or pin(files[path][0]) != expected_pin:
            raise ValueError(f'missing or mismatched configuration: {path}')
        expected.add(path)
        return files[path][1]
    for spec in cfg['workers'].values():
        worker = (live / 'Guard' / spec['config']).resolve()
        if not worker.is_relative_to(live / 'Guard'):
            raise ValueError('worker configuration escapes guard')
        if not hex_pin(spec.get('revision'), 40):
            raise ValueError('invalid worker revision')
        child(worker, spec['config_sha256'])
    for key in ('gap_progress', 'gap_repairs'):
        spec = cfg[key]
        child(spec['config'], spec['sha256'])
    gap_path = absolute(cfg['gap_progress']['config']).resolve()
    gap = files[gap_path][1]
    repair = files[absolute(cfg['gap_repairs']['config']).resolve()][1]
    if (absolute(gap['store']).resolve() != live / 'Store'
            or absolute(gap['stop_marker']).resolve() != live / 'Guard' / 'Stop.json'
            or gap['intake']['revision'] != cfg['revision']
            or not hex_pin(gap['intake']['reader']['revision'], 40)):
        raise ValueError('invalid gap configuration binding')
    if absolute(repair['gap_config']).resolve() != gap_path:
        raise ValueError('repair gap binding differs')
    binding = manifest.get('registry_binding')
    repair_pin = repair.get('registry_sha256')
    if binding is not None:
        if (not isinstance(binding, dict) or set(binding) != {'path', 'sha256'}
                or absolute(binding['path']).resolve() != absolute(repair['registry_config']).resolve()
                or not hex_pin(binding['sha256'])
                or (repair_pin is not None and repair_pin != binding['sha256'])):
            raise ValueError('registry binding differs from repair configuration')
        repair_pin = binding['sha256']
    registry = child(repair['registry_config'], repair_pin)
    if registry['reader_revision'] != gap['intake']['reader']['revision']:
        raise ValueError('registry reader revision differs')
    if 'owner_repo' in registry:
        child(registry['guard'], registry['guard_sha256'])
    if set(files) != expected:
        raise ValueError('manifest contains unexpected configuration files')
    private_directory(destination)
    inventory = []
    for index, (original, (content, _)) in enumerate(sorted(files.items(), key=lambda item: str(item[0]))):
        name = f'{index:03d}.json'
        target = destination / name
        with target.open('xb') as stream:
            stream.write(content)
        if pin(read_regular(target)) != pin(content):
            raise ValueError('restored file differs')
        inventory.append({'original': str(original), 'restored': name, 'sha256': pin(content)})
    result = {'status': 'config_only_verified', 'manifest_sha256': manifest_hash, 'files': inventory}
    with (destination / 'Inventory.json').open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    return result


def main():
    parser = argparse.ArgumentParser(description='Rehearse pinned configuration recovery offline')
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--live-root', required=True, type=Path)
    parser.add_argument('--destination', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = run(args.manifest, args.manifest_sha256, args.live_root, args.destination)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as error:
        print(json.dumps({'status': 'blocked', 'error': str(error)}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
