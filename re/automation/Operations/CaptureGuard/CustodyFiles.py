import json
import os
import pathlib


def safe_path(path):
    path = pathlib.Path(path).absolute()
    if any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)):
        raise ValueError('custody path is redirected')
    return path


def read(path):
    path = safe_path(path)
    if path.stat().st_size > 65536:
        raise ValueError('custody message too large')
    return json.loads(path.read_bytes())


def publish(path, value):
    path = safe_path(path)
    payload = json.dumps(value, sort_keys=True, indent=2).encode()
    temporary = path.with_suffix('.next')
    with temporary.open('xb') as output:
        output.write(payload)
        output.flush()
        os.fsync(output.fileno())
    temporary.rename(path)
