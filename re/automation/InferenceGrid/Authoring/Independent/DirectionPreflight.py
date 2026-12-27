# SPDX-License-Identifier: MIT
"""Reconcile a private direction evaluation with its independent owner settlement."""
from contextlib import closing
from pathlib import Path
import sqlite3
import os

from DirectionComparisonProof import Capture, checked_reader, frozen_inputs, measured_cases, pinned
from DirectionFixtureEvidence import verify
from GapExposure import Gather
from RuleContract import HEX, evaluation, load, require


def owner_inputs(attestation):
    plan = attestation['owner_request']
    require(Path(plan).is_absolute(), 'expected an absolute owner request')
    request = load(pinned(plan, attestation['owner_request_sha256']))
    require(request['operation'] == 'compare-direction-once' and request['rule_id'] == Capture.RULE_ID,
            'wrong comparison request')
    store = Capture.checked_path(request['store'])
    return request, store, Capture.checked_path(store / 'Exposure.sqlite3')


def preflight(args, rule, attestation):
    # The settlement producer is a separate delivery. Never infer settlement from a comparison alone.
    from DirectionEvaluation import custody, project

    require(args.slot == rule['rule_id'] == Capture.RULE_ID and rule['family'] == 'extrusion-direction'
            and len(rule['fields']) == 1 and rule['fields'][0]['name'] == 'direction'
            and rule['fields'][0]['type'] == 'vector3' and rule['fields'][0]['unit'] == 'unitless',
            'wrong direction rule')
    require(attestation['validation_evidence'] == 'blind' and attestation['private_until_settlement'] is True
            and attestation['record_sha256'] == args.record_sha256, 'missing private owner attestation')
    identity = attestation['owner_request_sha256']
    plan = attestation['owner_request']
    request, store, ledger = owner_inputs(attestation)
    require(ledger == args.exposure_store, 'the owner ledger differs from the reserved ledger')
    from BlindAdmission import direction_writer

    db = direction_writer(ledger)
    stamp = ledger.stat()
    marker = store / 'Stop.json'
    require(not marker.exists() and checked_reader(request['reader']) == Path(rule['reader_root']).resolve(strict=True),
            'stopped or different reader')
    ref = request['binding_sha256']
    require(HEX.fullmatch(ref), 'missing binding')
    path = Capture.checked_path(request['split'])
    split, binding = frozen_inputs(path, request['split_sha256'], request['frozen_revision'], request['binding'], ref)
    require(all(rule[key] == split[key] for key in ('implementation', 'reader_revision', 'rule_id')),
            'candidate differs from frozen rule')
    verify(request, binding)
    captures = Capture.checked_path(request['captures'])
    cases = measured_cases(split, binding, path, captures)
    target = store / 'DirectionChecks' / (ref + '.json')
    report_hash = attestation['comparison_sha256']
    proof = load(pinned(target, report_hash))
    require(proof['owner_request_sha256'] == identity and proof['synthetic'] is False
            and proof['kind'] == 'principal-boss-direction-comparison-proof' and proof['schema_version'] == 1
            and all(proof[k] == request[k] for k in ('rule_id', 'split_sha256', 'binding_sha256', 'frozen_revision'))
            and all(proof[k] == split[k] for k in ('reader_revision', 'rule_sha256')), 'wrong direction proof')
    draft = project(proof, split, cases, captures)
    draft['verifier'] = dict(report_sha256=report_hash, slot=args.slot, rule=split['rule_sha256'])
    draft['owner_request_sha256'] = identity
    exported = target.with_suffix('.rows.json')
    require(pinned(exported, attestation['rows_sha256']) == Capture.dump(draft).encode(), 'draft changed')
    validations = [item for item in rule['evaluations'] if item['role'] == 'validation']
    require(len(validations) == 1 and {item['role'] for item in rule['evaluations']} ==
            {'training', 'validation', 'regression', 'negative'}, 'incomplete direction evidence')
    row = validations[0]
    candidate = evaluation(load(pinned(Capture.ROOT / row['path'], row['sha256'])))
    require(Capture.dump(candidate) == Capture.dump(dict(draft, validation_evidence='blind')),
            'submitted direction evaluation differs from settled rows')
    history = load(pinned(request['exposure'], request['exposure_sha256']))
    claims = set(proof['claims'])
    expected = {'direction-split:' + request['split_sha256'], 'direction-binding:' + ref}
    for save in binding['saves']:
        expected.update(('archive:' + save['source_sha256'], 'direction-request:' + save['request_sha256']))
    require(len(expected) == 26 and expected <= claims and len(claims) == len(proof['claims']) == 50
            and all(sum(token.startswith(prefix) for token in claims) == 12
                    for prefix in ('resolved:', 'direction-geometry:')), 'incomplete reservation')
    prior = set(history['tokens'])
    live = Gather(ledger, history['baseline'], Capture.checked_path(request['snapshot']), history['snapshot_sha256'],
                  capture_roots=request['capture_roots'], archive_roots=request['archive_roots'],
                  selections=request['selections'], _writer=direction_writer if db is not None else None)
    owned = claims | {'direction-report:' + report_hash}
    require(history['status'] == live['status'] == 'complete' and prior.isdisjoint(owned)
            and set(live['tokens']) == prior | owned, 'history changed')
    Capture.exposed(set(draft['roster']), [Capture.checked_path(root) for root in request['read_roots']], Path(request['exposure']), captures)
    verify(request, binding)

    def check_settlement(db):
        custody(db, history, identity, report_hash, claims)
        require(not marker.exists() and os.path.samestat(ledger.stat(), stamp)
                and load(pinned(plan, identity)) == request and load(pinned(target, report_hash)) == proof
                and load(pinned(args.report, args.report_sha256)) == attestation, 'changed owner evidence')

    if db is None:
        with closing(sqlite3.connect(ledger.as_uri() + '?mode=ro', uri=True, timeout=1)) as db:
            db.execute('BEGIN')
            check_settlement(db)
    else:
        require(direction_writer(ledger) is db, 'direction reservation changed before settlement verification')
        check_settlement(db)
    return dict(status='ready_for_submission', knowledge_sha256=args.record_sha256, rows=12,
                verifier=draft['verifier'], native_acceptance='not_established')
