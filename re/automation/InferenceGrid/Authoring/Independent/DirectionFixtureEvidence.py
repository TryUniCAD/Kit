# SPDX-License-Identifier: MIT
"""Bind a completed, independently owned direction capture to the private comparison."""
import argparse
from contextlib import redirect_stderr, redirect_stdout
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from DirectionComparisonProof import Capture, checked_reader, frozen_inputs, measured_cases, pinned
from RuleContract import HEX, load, require, sha


def receipt(request):
    import DirectionFixtureDispatch as Fixture
    evidence = request['fixture']
    require(set(evidence) == {'profile', 'profile_sha256', 'snapshot', 'report_sha256'},
            'incomplete direction custody')
    profile = load(pinned(evidence['profile'], evidence['profile_sha256']))
    folder = Capture.checked_path(profile['directory'])
    captures = Capture.checked_path(request['captures'])
    require(captures == folder / 'Parts' and captures.is_dir()
            and all(profile[k] == request[k] for k in ('split', 'split_sha256', 'frozen_revision')),
            'owner fixture names another cohort')
    plan = folder / Fixture.REQUEST
    result = Fixture.Dispatch(profile, plan, profile['plan_sha256'], evidence['snapshot'], live=False)
    require(result.get('replayed') is True and result['status'] == 'measured'
            and result['report_sha256'] == evidence['report_sha256'] and HEX.fullmatch(evidence['report_sha256']),
            'no matching settled direction capture')
    author = result['author']
    reopened = load(pinned(folder / 'DirectionReopen.json', result['reopen']['receipt_sha256']))
    sources = {}
    for saved, observed in zip(author['saves'], reopened['observations'], strict=True):
        name = saved['file']
        require(name == observed['file'] and name not in sources and saved['sha256'] == observed['sha256'],
                'reopened direction save differs')
        sources[name] = (saved['sha256'], observed['measurement_sha256'])
    require(len(sources) == Fixture.BUDGET, 'missing direction saves')
    return sources


def verify(request, binding):
    require(binding['synthetic'] is False, 'synthetic direction captures have no native custody')
    files = receipt(request)
    for row in binding['saves']:
        name = row['source_file']
        require(name == row['save'] + '.SLDPRT' and row['record_file'] == row['save'] + '.json'
                and files.pop(name) == (row['source_sha256'], row['record_sha256']),
                'binding conflicts with owner receipts')
    require(not files, 'binding omitted a direction save')


def current(request, store, history):
    from GapExposure import Gather
    checked_reader(request['reader'])
    ledger = Capture.checked_path(store / 'Exposure.sqlite3')
    prior = load(pinned(history, request['exposure_sha256']))
    require(ledger.is_file() and prior['status'] == 'complete' and HEX.fullmatch(prior['baseline'])
            and HEX.fullmatch(prior['snapshot_sha256']), 'incomplete owner history')
    live = Gather(ledger, prior['baseline'], Capture.checked_path(request['snapshot']), prior['snapshot_sha256'],
                  capture_roots=request['capture_roots'], archive_roots=request['archive_roots'],
                  selections=request['selections'])
    require(live['status'] == 'complete' and set(live['tokens']) == set(prior['tokens']),
            'stale owner history')


def prepare(path, identity):
    request = load(pinned(path, identity))
    require(request['operation'] == 'compare-direction-once' and request['rule_id'] == Capture.RULE_ID
            and 'binding_sha256' not in request, 'expected an unbound comparison request')
    store = Capture.checked_path(request['store'])
    split = Capture.checked_path(request['split'])
    target = Capture.checked_path(request['binding'], strict=False)
    captures = Capture.checked_path(request['captures'])
    history = Capture.checked_path(request['exposure'])
    roots = [Capture.checked_path(root) for root in request['read_roots']]
    require(target == split.with_name('Binding.json') and not target.is_relative_to(Capture.ROOT)
            and roots and len(set(roots)) == len(roots), 'use a private split copy and distinct read roots')
    require(not (store / 'Stop.json').exists(), 'owner stopped')
    current(request, store, history)
    receipt(request)
    if not target.exists():
        Capture.bind(split, request['split_sha256'], request['frozen_revision'], captures, roots, history)
    pin = sha(target.read_bytes())
    frozen, binding = frozen_inputs(split, request['split_sha256'], request['frozen_revision'], target, pin)
    measured_cases(frozen, binding, split, captures)
    Capture.exposed({row['source_sha256'] for row in binding['saves']}, roots, history, captures)
    verify(request, binding)
    require(load(pinned(path, identity)) == request and not (store / 'Stop.json').exists(), 'owner request changed')
    current(request, store, history)
    pinned(target, pin)
    value = Capture.dump(dict(request, binding_sha256=pin)).encode()
    output = Capture.checked_path(store / ('DirectionRequest-' + identity + '.json'), strict=False)
    if output.exists():
        require(output.read_bytes() == value, 'existing owner request changed')
    else:
        with output.open('xb') as stream:
            stream.write(value)
            stream.flush()
            os.fsync(stream.fileno())
    return dict(status='bound', request_sha256=sha(value), binding_sha256=pin)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--request-sha256', required=True)
    args = parser.parse_args()
    try:
        with open(os.devnull, 'w') as quiet, redirect_stdout(quiet), redirect_stderr(quiet):
            result = prepare(args.request, args.request_sha256)
    except Exception:
        result = dict(status='held')
    print(json.dumps(dict(result, capture_authorized=False, publication=False, native_acceptance='not_established')))
    return 0 if result['status'] == 'bound' else 3


if __name__ == '__main__':
    raise SystemExit(main())
