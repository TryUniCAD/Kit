# SPDX-License-Identifier: MIT
"""Exercise split claims in separate offline processes with a private machine root."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def child(root, name, phase):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import DirectionFixtureDispatch as owner

    owner.machine_claims = lambda: root / 'shared'
    owner.BeforeCharge = lambda profile, raw: None
    config = root / (name + '.json')
    profile = dict(config=str(config), sha256=sha256(config.read_bytes()).hexdigest(),
                   directory=str(root / name), split_sha256='a' * 64)
    try:
        owner.BeforeLaunch(profile, b'', phase)
    except (ValueError, FileExistsError):
        return 3
    return 0


def main():
    if len(sys.argv) > 1:
        return child(Path(sys.argv[1]), *sys.argv[2:])
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        for folder in ('shared', 'alternate', 'first', 'second', 'third'):
            (root / folder).mkdir()
        for name, folder in [('first', 'shared'), ('second', 'alternate'), ('third', 'shared')]:
            (root / (name + '.json')).write_text(json.dumps(dict(direction_claims=str(root / folder))))

        def run(name, phase='direction-author'):
            return subprocess.run([sys.executable, '-IB', __file__, str(root), name, phase]).returncode

        assert run('second') == 3 and not list((root / 'alternate').iterdir())
        assert run('first') == 0
        claim = root / 'shared' / ('a' * 64 + '.claim')
        before = claim.read_bytes()
        assert run('first') == 3 and run('third') == 3
        assert run('third', 'direction-reopen') == 3
        assert run('first', 'direction-reopen') == 0 and claim.read_bytes() == before
    print('shared claim, alternate path, duplicate dispatch and reopen identity passed')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
