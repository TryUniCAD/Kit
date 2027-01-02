# SPDX-License-Identifier: MIT
"""Consume a pinned comparison once and keep its per-save details in the owner store."""
import argparse
from contextlib import closing, redirect_stderr, redirect_stdout
import json
import os
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from DirectionComparisonProof import Capture, compare, frozen_inputs, measured_cases, pinned
from GapExposure import Gather, _store
from RuleContract import HEX, load, require, sha


def reserve(db, history, tokens, owner, previous=()):
    with db:
        db.execute('BEGIN IMMEDIATE')
        current, _ = _store(db, history['baseline'], history['snapshot_sha256'])
        require(current.difference(previous).issubset(history['tokens']), 'history omits ledger exposures')
        for token in previous:
            rows = db.execute('SELECT worker, owner FROM exposure WHERE token=?', (token,)).fetchall()
            require(rows == [(Capture.RULE_ID, owner)], 'exposure custody changed')
        for token in sorted(tokens):
            require(not db.execute('SELECT 1 FROM exposure WHERE token=?', (token,)).fetchone(),
                    'direction control already consumed')
            db.execute('INSERT INTO exposure(worker,token,owner) VALUES(?,?,?)', (Capture.RULE_ID, token, owner))


def run(plan, identity):
    def read():
        return load(pinned(plan, identity))

    request = read()
    require(request['operation'] == 'compare-direction-once' and request['rule_id'] == Capture.RULE_ID,
            'unexpected owner operation')
    directory = Capture.checked_path(request['store'])
    ledger = Capture.checked_path(directory / 'Exposure.sqlite3')
    require(ledger.is_file(), 'missing existing owner ledger')
    original = ledger.stat()
    captures = Capture.checked_path(request['captures'])
    split_path = Capture.checked_path(request['split'])
    binding_path = Capture.checked_path(request['binding'])
    exposure = Capture.checked_path(request['exposure'])
    roots = [Capture.checked_path(root) for root in request['read_roots']]
    require(roots and len(set(roots)) == len(roots), 'missing or repeated reader roots')
    split_pin, binding_pin = request['split_sha256'], request['binding_sha256']
    revision = request['frozen_revision']
    split, binding = frozen_inputs(split_path, split_pin, revision, binding_path, binding_pin)
    sources = {row['source_sha256'] for row in binding['saves']}
    require(len(sources) == len(binding['saves']) == 12 and all(HEX.fullmatch(h) for h in sources),
            'incomplete bound sources')
    history = load(pinned(exposure, request['exposure_sha256']))
    known = set(history['tokens'])
    require(history['status'] == 'complete' and HEX.fullmatch(history['baseline'])
            and HEX.fullmatch(history['snapshot_sha256']), 'complete history required')
    tokens = {'archive:' + pin for pin in sources} | {'direction-split:' + split_pin,
              'direction-binding:' + binding_pin} | {'direction-request:' + s['request_sha256'] for s in binding['saves']}
    output = directory / 'DirectionChecks'
    output.mkdir(exist_ok=True)
    target = Capture.checked_path(output / (binding_pin + '.json'), strict=False)

    claimed = set()

    def native_receipts():
        if not binding['synthetic']:
            from DirectionFixtureEvidence import verify as check_capture
            check_capture(request, binding)
        else:
            require('fixture' not in request, 'synthetic input cannot claim native custody')

    def verify():
        require(not (directory / 'Stop.json').exists() and read() == request, 'stopped or changed')
        require(not target.exists() and os.path.samestat(original, Capture.checked_path(ledger).stat()), 'owner output changed')
        require(history == load(pinned(exposure, request['exposure_sha256'])), 'changed history')
        Capture.exposed(sources, roots, exposure, captures)
        require(not tokens & known, 'previously exposed direction controls')
        snapshot = Capture.checked_path(request['snapshot'])
        live = Gather(ledger, history['baseline'], snapshot, history['snapshot_sha256'],
                      capture_roots=request['capture_roots'], archive_roots=request['archive_roots'],
                      selections=request['selections'])
        require(live['status'] == 'complete' and set(live['tokens']) == known | claimed,
                'current exposure differs from owner inventory')

    verify()
    with closing(sqlite3.connect(ledger.as_uri() + '?mode=rw', uri=True, timeout=1)) as db:
        def before_observe(cases):
            native_receipts()
            verify()
            reserve(db, history, tokens, identity)
            claimed.update(tokens)
            from convert.adapters.solidworks.Container.Container import SldprtArchive
            extra = set()
            for _, _, pair in cases:
                for control, _, _, raw in pair:
                    streams = SldprtArchive.from_bytes(raw).streams
                    resolved = streams['Contents/Config-0-ResolvedFeatures']
                    require(resolved, 'missing resolved features')
                    part = control['part']
                    geometry = [part['sketch_plane'], part['reverse_direction'], float(part['depth_mm']),
                                [[float(x), float(y)] for x, y in part['profile_mm']]]
                    extra.update(('resolved:' + sha(resolved), 'direction-geometry:' + sha(Capture.dump(geometry).encode())))
            require(len(extra) == 24 and not extra & known, 'repeated or exposed controls')
            reserve(db, history, extra, identity, tokens)
            tokens.update(extra)
            claimed.update(extra)
            verify()

        result = compare(split_path, split_pin, revision, binding_path, binding_pin, captures,
                         Path(request['reader']), before_observe=before_observe)
        verify()
        require(frozen_inputs(split_path, split_pin, revision, binding_path, binding_pin) == (split, binding),
                'changed frozen inputs')
        measured_cases(split, binding, split_path, captures)
        native_receipts()
        verify()
        reserve(db, history, (), identity, tokens)
        result['owner_request_sha256'] = identity
        result['claims'] = sorted(tokens)
        raw = Capture.dump(result).encode()
        with target.open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        require(read() == request and not (directory / 'Stop.json').exists()
                and os.path.samestat(original, Capture.checked_path(ledger).stat())
                and pinned(target, sha(raw)) == raw, 'report changed before settlement')
        reserve(db, history, {'direction-report:' + sha(raw)}, identity, tokens)
        return dict(status=result['status'], report_sha256=sha(raw), synthetic=result['synthetic'])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--request-sha256', required=True)
    args = parser.parse_args()
    try:
        with open(os.devnull, 'w') as quiet, redirect_stdout(quiet), redirect_stderr(quiet):
            result = run(args.request, args.request_sha256)
    except Exception:
        result = dict(status='held')
    print(json.dumps(dict(result, diagnostic_only=True, publication=False, native_acceptance='not_established')))
    return 0 if result['status'] == 'agreed' else 3


if __name__ == '__main__':
    raise SystemExit(main())
