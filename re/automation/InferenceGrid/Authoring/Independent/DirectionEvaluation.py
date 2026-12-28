# SPDX-License-Identifier: MIT
"""Reconcile a settled twelve-save comparison into private, unadmitted direction rows."""
import argparse
from contextlib import closing, redirect_stderr, redirect_stdout
import json
import os
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from DirectionComparisonProof import Capture, frozen_inputs, measured_cases, pinned
from GapExposure import _store
from RuleContract import HEX, load, require, sha
from RuleGate import agrees


def custody(db, history, owner, report_hash, claims):
    _store(db, history['baseline'], history['snapshot_sha256'])
    tokens = set(claims) | {'direction-report:' + report_hash}
    rows = db.execute('SELECT worker, token, owner FROM exposure WHERE owner=?', (owner,)).fetchall()
    require(set(rows) == {(Capture.RULE_ID, token, owner) for token in tokens}, 'incomplete settlement')
    for token in tokens:
        require(db.execute('SELECT count(*) FROM exposure WHERE token=?', (token,)).fetchone() == (1,),
                'overlapping ownership')


def project(proof, split, cases, root):
    require(proof['status'] == 'agreed' and proof['diagnostic_only'] is True and proof['publication'] is False
            and proof['native_acceptance'] == 'not_established' and proof['distinct_measured_directions'] == 6,
            'comparison did not agree')
    by_save = {row['save']: row for row in proof['rows']}
    require(len(by_save) == len(proof['rows']) == 12, 'expected twelve distinct saves')
    rows = []
    for case, measured, pair in cases:
        for control, _, bound, _ in pair:
            row = by_save.pop(control['save'])
            vector = row['predicted']
            require(row['case_id'] == case and row['source_sha256'] == bound['source_sha256']
                    and row['measurement_sha256'] == bound['record_sha256'] and row['matched'] is True
                    and isinstance(vector, list) and len(vector) == 3 and all(Capture.number(x) for x in vector)
                    and Capture.dump(row['measured']) == Capture.dump(list(measured))
                    and agrees('direction', vector, measured, 'unitless'), 'mismatched direction observation')
            rows.append(dict(row, field='direction', reason=None, source_path=str(root / bound['source_file']),
                             measurement_path=str(root / bound['record_file'])))
    require(not by_save and len({tuple(row['measured']) for row in rows}) == 6, 'incomplete control set')
    return dict(schema_version=1, rule_id=Capture.RULE_ID, family='extrusion-direction',
                rule_sha256=split['rule_sha256'], implementation=split['implementation'],
                reader_revision=split['reader_revision'], role='validation', validation_evidence='unadmitted',
                lineage='principal-direction-' + proof['split_sha256'], synthetic=proof['synthetic'],
                rows=rows, roster=sorted(row['source_sha256'] for row in rows),
                publication=False, native_acceptance='not_established')


def reconcile(plan, owner, report_hash):
    request = load(pinned(plan, owner))
    require(request['operation'] == 'compare-direction-once' and request['rule_id'] == Capture.RULE_ID,
            'unexpected owner operation')
    directory = Capture.checked_path(request['store'])
    ledger = Capture.checked_path(directory / 'Exposure.sqlite3')
    stamp = ledger.stat()
    require(not (directory / 'Stop.json').exists(), 'stopped')
    ref = request['binding_sha256']
    require(HEX.fullmatch(ref), 'invalid binding identity')
    target = directory / 'DirectionChecks' / (ref + '.json')
    proof = load(pinned(target, report_hash))
    require(proof['kind'] == 'principal-boss-direction-comparison-proof' and proof['schema_version'] == 1
            and proof['owner_request_sha256'] == owner
            and all(proof[k] == request[k] for k in ('rule_id', 'split_sha256', 'binding_sha256', 'frozen_revision')),
            'wrong owner comparison')
    history = load(pinned(request['exposure'], request['exposure_sha256']))
    with closing(sqlite3.connect(ledger.as_uri() + '?mode=ro', uri=True, timeout=1)) as db:
        custody(db, history, owner, report_hash, proof['claims'])
        path = Capture.checked_path(request['split'])
        split, binding = frozen_inputs(path, request['split_sha256'], request['frozen_revision'],
                                       request['binding'], ref)
        require(proof['synthetic'] is binding['synthetic']
                and all(proof[k] == split[k] for k in ('rule_sha256', 'reader_revision')),
                'wrong rule or capture type')
        captures = Capture.checked_path(request['captures'])
        cases = measured_cases(split, binding, path, captures)
        expected = {'direction-split:' + request['split_sha256'], 'direction-binding:' + ref}
        for bound in binding['saves']:
            expected.update(('archive:' + bound['source_sha256'], 'direction-request:' + bound['request_sha256']))
        claims = set(proof['claims'])
        require(len(expected) == 26 and expected <= claims and len(claims) == len(proof['claims']) == 50
                and all(sum(token.startswith(kind) for token in claims) == 12
                        for kind in ('resolved:', 'direction-geometry:')), 'wrong cohort')
        draft = project(proof, split, cases, captures)
        draft['verifier'] = dict(report_sha256=report_hash, slot=Capture.RULE_ID, rule=proof['rule_sha256'])
        draft['owner_request_sha256'] = owner
        raw = Capture.dump(draft).encode()
        destination = Capture.checked_path(target.with_suffix('.rows.json'), strict=False)
        db.execute('BEGIN')
        custody(db, history, owner, report_hash, claims)
        require(os.path.samestat(stamp, Capture.checked_path(ledger).stat()) and load(pinned(plan, owner)) == request
                and load(pinned(target, report_hash)) == proof and not (directory / 'Stop.json').exists(),
                'owner state changed')
        with destination.open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        return dict(status='prepared', rows=len(draft['rows']), sha256=sha(raw), synthetic=draft['synthetic'])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--request', required=True, type=Path)
    parser.add_argument('--request-sha256', required=True)
    parser.add_argument('--report-sha256', required=True)
    args = parser.parse_args()
    try:
        with open(os.devnull, 'w') as quiet, redirect_stdout(quiet), redirect_stderr(quiet):
            result = reconcile(args.request, args.request_sha256, args.report_sha256)
    except Exception:
        result = dict(status='held')
    print(json.dumps(dict(result, publication=False, native_acceptance='not_established')))
    return 0 if result['status'] == 'prepared' else 3


if __name__ == '__main__':
    raise SystemExit(main())
