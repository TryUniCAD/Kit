# SPDX-License-Identifier: MIT
"""Prepare private direction owner files after offline eligibility inspection."""
from argparse import ArgumentParser
from hashlib import sha256
import importlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def build(config_path, config_digest, snapshot, destination, *, diagnostic=None):
    if diagnostic is None:
        diagnostic = {}
    diagnostic['reason'] = 'input'
    require(re.fullmatch(r'[0-9a-f]{64}', config_digest) and re.fullmatch(r'[0-9a-f]{64}', snapshot),
            'invalid caller digest')
    diagnostic['reason'] = 'config'
    config = Path(config_path)
    require(config.is_absolute() and config.resolve(strict=True) == config, 'invalid configuration path')
    raw_config = config.read_bytes()
    require(sha256(raw_config).hexdigest() == config_digest, 'configuration digest differs')
    bootstrap = json.loads(raw_config)
    capture_root = Path(bootstrap['capture_root'])
    require(capture_root.is_absolute() and capture_root.resolve(strict=True) == capture_root, 'invalid capture root')
    owner_modules = capture_root / 're/automation/InferenceGrid/Authoring/Independent'
    require(owner_modules.resolve(strict=True) == owner_modules, 'redirected owner modules')
    sys.path.insert(0, str(owner_modules))
    Direction = importlib.import_module('DirectionFixtureDispatch')
    owned = Direction.Owned
    config = owned.Canonical(config_path)
    settings = owned.Read(config, config_digest)
    allowance = settings['direction_fixture']
    keys = ('capture_budget', 'directory', 'split', 'split_sha256', 'frozen_revision', 'plan_sha256')
    require(isinstance(allowance, dict) and set(allowance) == set(keys), 'invalid approved allowance')
    profile = {key: allowance[key] for key in keys}
    profile.update(config=str(config), sha256=config_digest)
    diagnostic['reason'] = 'destination'
    destination = Path(destination)
    require(destination.is_absolute() and destination.name not in ('', '.', '..'), 'invalid destination')
    parent = owned.Canonical(destination.parent)
    root = Direction.Capture.ROOT
    output = owned.Canonical(profile['directory'])
    require(not parent.is_relative_to(root) and not parent.is_relative_to(config.parent)
            and not parent.is_relative_to(output), 'invalid private destination')
    exists = destination.exists()
    if exists:
        diagnostic['reason'] = 'output_exists'
    require(not exists, 'invalid private destination')
    diagnostic['reason'] = 'plan'
    raw, _ = Direction.plan(profile['split'], profile['split_sha256'], profile['frozen_revision'])
    require(sha256(raw).hexdigest() == profile['plan_sha256'], 'approved plan digest differs')
    profile_raw = owned.Record(profile)
    with TemporaryDirectory(prefix='.direction-profile-', dir=parent) as temporary:
        candidate = Path(temporary) / 'DirectionPlan.json'
        owned.WriteNew(candidate, raw)
        diagnostic['reason'] = 'inspection'
        result = Direction.Dispatch(profile, candidate, profile['plan_sha256'], snapshot, live=False)
        require(result.get('status') == 'eligible' and result.get('budget') == Direction.BUDGET,
                'offline inspection refused')
        require(owned.Read(config, config_digest) == settings and candidate.read_bytes() == raw,
                'inputs changed during inspection')
        diagnostic['reason'] = 'publication'
        destination.mkdir(mode=0o700)
        created = []
        try:
            for name, content in (('DirectionPlan.json', raw), ('DirectionProfile.json', profile_raw)):
                path = destination / name
                created.append(path)
                owned.WriteNew(path, content)
        except BaseException:
            for path in created:
                path.unlink(missing_ok=True)
            destination.rmdir()
            raise
    return {'status': 'eligible', 'budget': Direction.BUDGET, 'files': 2, 'capture_authorized': False}


def main():
    parser = ArgumentParser(allow_abbrev=False)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--config-sha256', required=True)
    parser.add_argument('--snapshot', required=True)
    parser.add_argument('--destination', required=True, type=Path)
    args = parser.parse_args()
    diagnostic = {}
    try:
        result = build(args.config, args.config_sha256, args.snapshot, args.destination, diagnostic=diagnostic)
    except Exception:
        print(json.dumps({'status': 'held', 'capture_authorized': False,
                          'reason': diagnostic.get('reason', 'unknown')}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
