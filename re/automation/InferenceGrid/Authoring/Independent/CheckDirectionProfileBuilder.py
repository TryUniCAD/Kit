# SPDX-License-Identifier: MIT
"""Exercise the builder in a subprocess with synthetic owner dependencies."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    with TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        scripts = root / 'scripts'
        scripts.mkdir()
        capture_root = root / 'checkout'
        owner_modules = capture_root / 're/automation/InferenceGrid/Authoring/Independent'
        owner_modules.mkdir(parents=True)
        source = Path(__file__).with_name('DirectionProfileBuilder.py')
        shutil.copyfile(source, scripts / source.name)
        (owner_modules / 'DirectionFixtureDispatch.py').write_text('''
import json
from hashlib import sha256
from pathlib import Path
class Capture:
 ROOT = Path(__file__).parents[5]
class Owned:
 @staticmethod
 def Canonical(path):
  path = Path(path)
  if not path.is_absolute() or path.resolve(strict=True) != path: raise ValueError()
  return path
 @staticmethod
 def Read(path, digest):
  raw = path.read_bytes()
  if sha256(raw).hexdigest() != digest: raise ValueError()
  return json.loads(raw)
 @staticmethod
 def Record(value): return (json.dumps(value, sort_keys=True) + "\\n").encode()
 @staticmethod
 def WriteNew(path, raw):
  with path.open('xb') as file: file.write(raw)
BUDGET = 12
def plan(*args): return b'synthetic plan', []
def Dispatch(profile, path, digest, snapshot, *, live=False):
 if live: raise ValueError()
 if snapshot == '2' * 64: raise ValueError('sensitive owner detail')
 if snapshot == '0' * 64: return {'status': 'held'}
 return {'status': 'eligible', 'budget': 12}
''')
        config_dir = root / 'owner'
        config_dir.mkdir()
        output = root / 'capture'
        output.mkdir()
        allowance = dict(capture_budget=12, directory=str(output), split='synthetic', split_sha256='1' * 64,
                         frozen_revision='2' * 40, plan_sha256=sha256(b'synthetic plan').hexdigest())
        config = config_dir / 'config.json'
        config.write_text(json.dumps(dict(capture_root=str(capture_root), direction_fixture=allowance)))
        pin = sha256(config.read_bytes()).hexdigest()
        command = [sys.executable, '-IB', str(scripts / source.name), '--config', str(config),
                   '--config-sha256', pin, '--snapshot']
        target = root / 'released'
        good = subprocess.run([*command, '1' * 64, '--destination', str(target)], capture_output=True, text=True)
        assert good.returncode == 0 and json.loads(good.stdout)['status'] == 'eligible'
        assert {p.name for p in target.iterdir()} == {'DirectionPlan.json', 'DirectionProfile.json'}
        assert json.loads((target / 'DirectionProfile.json').read_text())['sha256'] == pin
        held_target = root / 'held'
        held = subprocess.run([*command, '0' * 64, '--destination', str(held_target)], capture_output=True, text=True)
        assert held.returncode == 1 and json.loads(held.stdout)['status'] == 'held' and not held_target.exists()
        assert json.loads(held.stdout)['reason'] == 'inspection'
        for snapshot, digest, reason in [('2' * 64, pin, 'inspection'), ('1' * 64, '0' * 64, 'config'),
                                         ('invalid', pin, 'input')]:
            probe = command.copy()
            probe[probe.index(pin)] = digest
            refused = subprocess.run([*probe, snapshot, '--destination', str(held_target)], capture_output=True, text=True)
            assert refused.returncode == 1 and not refused.stderr and not held_target.exists()
            assert json.loads(refused.stdout) == {'status': 'held', 'capture_authorized': False, 'reason': reason}
        repeat = subprocess.run([*command, '1' * 64, '--destination', str(target)], capture_output=True, text=True)
        assert repeat.returncode == 1 and json.loads(repeat.stdout)['status'] == 'held'
        assert json.loads(repeat.stdout)['reason'] == 'output_exists'
    print('synthetic process smoke passed: eligible, held and existing destination')


if __name__ == '__main__':
    main()
