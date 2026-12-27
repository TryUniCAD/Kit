# SPDX-License-Identifier: MIT
"""Compare a frozen principal-boss capture binding with the offline rule."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
from struct import error as StructError
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(path) for path in (HERE.parent, HERE, HERE.parents[1], HERE.parents[2])]

import DirectionCaptureRequests as Capture
from RuleContract import REV, load, pinned_bytes, sha
from RunPrincipalBossDirection import READER_REV


def pinned(path, expected):
    path = Capture.checked_path(path)
    Capture.require(path.is_file(), 'expected a regular file: ' + path.name)
    return pinned_bytes(path, expected, Capture.ROOT)


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True,
                            env=dict(os.environ, GIT_NO_LAZY_FETCH='1'))
    Capture.require(result.returncode == 0, 'local Git check failed: ' + args[0])
    return result.stdout


def frozen_inputs(split_path, split_sha256, frozen_revision, binding_path, binding_sha256):
    raw = pinned(split_path, split_sha256)
    Capture.require(REV.fullmatch(frozen_revision), 'frozen revision must be a full commit ID')
    split_name = Capture.FROZEN_SPLIT.relative_to(Capture.ROOT).as_posix()
    Capture.require(git(Capture.ROOT, 'cat-file', '-t', frozen_revision).strip() == b'commit'
                    and git(Capture.ROOT, 'cat-file', 'blob', frozen_revision + ':' + split_name) == raw,
                    'split differs from the frozen commit')
    split = load(raw)
    binding = load(pinned(binding_path, binding_sha256))
    Capture.require(isinstance(split, dict) and isinstance(binding, dict), 'expected split and binding objects')
    Capture.require(split['kind'] == 'principal-boss-direction-capture-split'
                    and split['schema_version'] == 1 and split['status'] == 'frozen_before_capture'
                    and split['capture_authorized'] is False and split['publication'] is False
                    and split['native_acceptance'] == 'not_established',
                    'expected frozen principal-boss capture split')
    Capture.require(binding['kind'] == 'principal-boss-direction-capture-binding'
                    and binding['schema_version'] == 1 and type(binding['synthetic']) is bool
                    and binding['status'] == ('bound_synthetic' if binding['synthetic'] else 'bound')
                    and binding['rule_run'] is False and binding['part_parsed'] is False
                    and binding['capture_authorized'] is False and binding['native_acceptance'] == 'not_established'
                    and type(binding['exposure_sources_scanned']) is int and binding['exposure_sources_scanned'] > 0
                    and binding['split'] == dict(path='Split.json', sha256=split_sha256, frozen_revision=frozen_revision),
                    'expected a capture binding for the exact frozen split')
    Capture.require(all(split[k] == binding[k] == value for k, value in
                        (('rule_id', Capture.RULE_ID), ('reader_revision', READER_REV))), 'unexpected rule or reader revision')
    implementation = split['implementation']
    rule_sha = sha(json.dumps(implementation, sort_keys=True, separators=(',', ':')).encode())
    Capture.require(rule_sha == split['rule_sha256'] == binding['rule_sha256'], 'rule hash differs from the binding')
    for entry, expected in ((split['generator'], Path(Capture.__file__).resolve()),
                            (split['rule_binding'], Capture.BINDING)):
        Capture.require(entry['path'] == expected.relative_to(Capture.ROOT).as_posix(), 'unexpected frozen dependency path')
        pinned(expected, entry['sha256'])
    paths = set()
    for entry in implementation:
        path = Capture.ROOT / entry['path']
        Capture.require(path.is_relative_to(Capture.ROOT / 're/automation') and '..' not in path.parts
                        and path not in paths, 'unexpected rule implementation path')
        pinned(path, entry['sha256'])
        paths.add(path)
    Capture.require(HERE / 'PrincipalBossDirection.py' in paths, 'frozen implementation omits the observer')
    return split, binding


def measured_cases(split, binding, split_path, captures):
    Capture.check_roster(split['cases'])
    saves = {entry['save']: entry for entry in binding['saves']}
    Capture.require(len(saves) == len(binding['saves']) == 12, 'expected twelve unique bound saves')
    cases, requests = [], []
    for case in split['cases']:
        pair = []
        entries = {entry['save']: entry for entry in case['saves']}
        for tag in Capture.TAGS:
            name = 'D' + case['case_id'][:10] + tag
            Capture.require(Capture.SAVE.fullmatch(name) and name in entries and name in saves, 'missing frozen paired save')
            entry, bound = entries[name], saves[name]
            request_name = 'Requests/' + name + '.json'
            Capture.require(entry['request'] == request_name and entry['request_sha256'] == bound['request_sha256'],
                            'request pin differs from binding: ' + name)
            request = Capture.check_request(load(pinned(split_path.parent / request_name, entry['request_sha256'])))
            Capture.require(request['save'] == name and request['case_id'] == bound['case_id'] == case['case_id']
                            and request['seed'] == split['seed'] and request['file'] == bound['source_file']
                            and request['record']['file'] == bound['record_file'], 'save differs from frozen request: ' + name)
            raw = pinned(captures / bound['source_file'], bound['source_sha256'])
            measurement = load(pinned(captures / bound['record_file'], bound['record_sha256']))
            Capture.require(isinstance(measurement, dict), 'expected a measurement object: ' + name)
            Capture.check_record(measurement, request, bound['source_sha256'])
            Capture.require(measurement['synthetic'] is binding['synthetic'], 'capture type differs from binding: ' + name)
            requests.append(request)
            pair.append((request, measurement, bound, raw))
        (first, a, _, _), (second, b, _, _) = pair
        measured = Capture.check_pair(first, second, a, b)
        build = first.get('build_expectation')
        Capture.require(build is None or measured == tuple(build['world_direction']),
                        'measured direction differs from the frozen build: ' + case['case_id'])
        cases.append((case['case_id'], measured, pair))
    prior = set()
    if not binding['synthetic']:
        evidence, prior = Capture.prior_values()
        Capture.require(evidence == split['prior_evidence'], 'prior evidence differs from frozen roster')
    Capture.require(Capture.plan_checks(requests, prior) == split['plan_checks'], 'frozen plan checks differ')
    Capture.require(len({bound['source_sha256'] for _, _, pair in cases for _, _, bound, _ in pair}) == 12,
                    'two saves contain the same source bytes')
    Capture.require(len({measured for _, measured, _ in cases}) == 6, 'expected six distinct signed directions')
    return cases


def checked_reader(reader):
    reader = Capture.checked_path(reader, reserved=False)
    Capture.require(Path(os.fsdecode(git(reader, 'rev-parse', '--show-toplevel').strip())) == reader
                    and git(reader, 'rev-parse', 'HEAD').strip().decode('ascii') == READER_REV
                    and not git(reader, 'status', '--porcelain', '--untracked-files=no')
                    and not git(reader, 'status', '--porcelain', '--untracked-files=all', '--ignored=matching', '--', 'src'),
                    'reader source checkout differs from the pinned revision')
    return reader


def compare(split_path, split_sha256, frozen_revision, binding_path, binding_sha256, captures, reader, *, before_observe=None):
    split_path = Capture.checked_path(split_path)
    captures = Capture.checked_path(captures)
    split, binding = frozen_inputs(split_path, split_sha256, frozen_revision, binding_path, binding_sha256)
    Capture.require(binding['synthetic'] or before_observe is not None, 'use the one-shot owner check for actual saves')
    cases = measured_cases(split, binding, split_path, captures)
    reader = checked_reader(reader)
    reader_src = Capture.checked_path(reader / 'src', reserved=False)
    sys.path.insert(0, str(reader_src))
    try:
        if before_observe is not None:
            before_observe(cases)
        from PrincipalBossDirection import observe
        from RuleGate import agrees

        rows = []
        for case_id, measured, pair in cases:
            for request, _, bound, raw in pair:
                row = dict(case_id=case_id, save=request['save'], source_sha256=bound['source_sha256'],
                           measurement_sha256=bound['record_sha256'], measured=list(measured))
                try:
                    predicted = observe(raw)['direction']
                    Capture.require(isinstance(predicted, (tuple, list)) and len(predicted) == 3
                                    and all(Capture.number(value) for value in predicted), 'invalid predicted vector')
                except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, StructError) as error:
                    rows.append(dict(row, predicted=None, matched=None, reason=str(error) or type(error).__name__))
                    continue
                rows.append(dict(row, predicted=list(predicted), matched=agrees('direction', predicted, measured, 'unitless')))
    finally:
        sys.path.remove(str(reader_src))
    status = 'agreed' if all(row['matched'] is True for row in rows) else 'incomplete_or_disagreed'
    return dict(kind='principal-boss-direction-comparison-proof', schema_version=1, status=status,
                rule_id=Capture.RULE_ID, rule_sha256=split['rule_sha256'], reader_revision=READER_REV,
                frozen_revision=frozen_revision, split_sha256=split_sha256, binding_sha256=binding_sha256,
                synthetic=binding['synthetic'], diagnostic_only=True, publication=False,
                native_acceptance='not_established', distinct_measured_directions=6, rows=rows)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--split', dest='split_path', type=Path, required=True)
    parser.add_argument('--binding', dest='binding_path', type=Path, required=True)
    for flag in ('captures', 'reader'):
        parser.add_argument('--' + flag, type=Path, required=True)
    for flag in ('split-sha256', 'binding-sha256', 'frozen-revision'):
        parser.add_argument('--' + flag, required=True)
    try:
        report = compare(**vars(parser.parse_args()))
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, ImportError) as error:
        parser.exit(2, 'refused: ' + (str(error) or type(error).__name__) + '\n')
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    return 0 if report['status'] == 'agreed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
