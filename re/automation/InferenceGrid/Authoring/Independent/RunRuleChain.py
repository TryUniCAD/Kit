# SPDX-License-Identifier: MIT
"""Run a pinned rule gate, knowledge apply and research lookup, with crash recovery."""
import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time

from GapKnowledge import Store
from RuleContract import REV, load, record, requires_admission, rule_hashes, verdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def pause(stage):
    marker = os.environ.get('RULE_CHAIN_TEST_AFTER_' + stage.upper())
    if marker:
        Path(marker).write_text('ready\n')
        while Path(marker).exists():
            time.sleep(.05)


def prepare(raw, directory, reader_root):
    data = load(raw)
    if not isinstance(data, dict):
        raise ValueError('knowledge must be an object')
    for key, expected in (('publication', False), ('native_acceptance', 'not_established')):
        if key in data and data.pop(key) != expected:
            raise ValueError('invalid producer metadata: ' + key)
    # Provenance only: patch delivery rewrites commit ids, so the hashes carry the freeze.
    freeze = data.pop('freeze_commit', None)
    if freeze is not None and (not isinstance(freeze, str) or not REV.fullmatch(freeze)):
        raise ValueError('invalid producer metadata: freeze_commit')
    if 'rule_sha256' in data:
        implementations = data.get('implementation', [])
        if not implementations or data.pop('rule_sha256') not in rule_hashes(implementations, data.get('reader_revision')):
            raise ValueError('producer rule hash differs from implementation')
    if not isinstance(data.get('conditions'), dict):
        raise ValueError('missing conditions')
    for key in ('container_version', 'generation', 'native_class', 'schema'):
        data['conditions'].setdefault(key, 'unresolved')
    if not data.get('reader_root'):
        if reader_root is None:
            raise ValueError('--reader-root is required to prepare a record without reader pins')
        data['reader_root'] = str(reader_root.resolve(strict=True))
    elif reader_root is not None and Path(data['reader_root']).resolve() != reader_root.resolve():
        raise ValueError('supplied reader differs from record')
    if not data.get('reader_files'):
        path = 'src/convert/__init__.py'
        data['reader_files'] = [{'path': path, 'sha256': hashlib.sha256((Path(data['reader_root']) / path).read_bytes()).hexdigest()}]
    for ref in data.get('evaluations', []):
        path = (directory / Path(ref['path']).name).resolve(strict=True)
        if path.parent != directory or hashlib.sha256(path.read_bytes()).hexdigest() != ref['sha256']:
            raise ValueError('evaluation directory does not contain the exact pinned file: ' + ref['path'])
        ref['path'] = str(path)
    record(data)
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def save_prepared(store, raw):
    directory = store / 'Prepared'
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (hashlib.sha256(raw).hexdigest() + '.json')
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError('prepared knowledge object differs')
        return path
    fd, name = tempfile.mkstemp(prefix='.candidate-', dir=directory)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', required=True, type=Path)
    parser.add_argument('--record-sha256', help='require these exact input bytes before opening the store')
    parser.add_argument('--evaluations', required=True, type=Path)
    parser.add_argument('--store', required=True, type=Path)
    parser.add_argument('--before', type=Path)
    parser.add_argument('--after', type=Path)
    parser.add_argument('--prepare', action='store_true', help='create a pinned candidate from a producer record without altering input')
    parser.add_argument('--reader-root', type=Path)
    parser.add_argument('--evidence-level', choices=('blind', 'disclosed_disjoint'), default='blind')
    for name in ('exposure-store', 'report', 'admission-config'):
        parser.add_argument('--' + name, type=Path)
    for name in ('report-sha256', 'slot', 'admission-revision'):
        parser.add_argument('--' + name)
    args = parser.parse_args()
    admission = (args.exposure_store, args.report, args.report_sha256, args.slot)
    if (args.admission_config is None) != (args.admission_revision is None) or (args.admission_config and not all(admission)):
        raise ValueError('incomplete supervisor admission pins')
    if any(value is not None for value in admission) and (not all(admission) or not args.record_sha256 or args.prepare):
        raise ValueError('use every admission pin including the digest of the unmodified record')
    if bool(args.before) != bool(args.after):
        raise ValueError('both rankings must be supplied together')
    original = args.record.resolve()
    original_raw = original.read_bytes()
    original_hash = hashlib.sha256(original_raw).hexdigest()
    if args.record_sha256 is not None and args.record_sha256 != original_hash:
        raise ValueError('input record SHA-256 differs')
    evidence_dir = args.evaluations.resolve(strict=True)
    args.store.mkdir(parents=True, exist_ok=True)
    raw = prepare(original_raw, evidence_dir, args.reader_root) if args.prepare else original_raw
    source = save_prepared(args.store, raw).resolve() if args.prepare else original
    rule = record(load(raw))
    from RuleContract import pinned_bytes
    for ref in rule['evaluations']:
        path = Path(ref['path'])
        path = path if path.is_absolute() else ROOT / path
        if path.resolve().parent != evidence_dir:
            raise ValueError('evaluation reference is outside the supplied directory: ' + ref['path'])
        if ref['role'] == 'validation' and not all(admission):
            evaluation = load(pinned_bytes(path, ref['sha256'], ROOT))
            if requires_admission(rule['rule_id'], evaluation):
                raise ValueError('verifier-backed evaluation requires pinned admission')
    # The operation identity includes exact candidate and optional ranking bytes.
    request = {'record_path': str(source), 'record_sha256': hashlib.sha256(raw).hexdigest(),
               'evaluations': str(evidence_dir),
               'rankings': [{'path': str(p.resolve()), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                            for p in (args.before, args.after) if p]}
    if all(admission):
        request['admission'] = dict(report=str(args.report.resolve(strict=True)), report_sha256=args.report_sha256,
                                    slot=args.slot, exposure_store=str(args.exposure_store))
    key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    with ExitStack() as locks:
        lock = sqlite3.connect(args.store / 'ChainLock.sqlite3', timeout=3600, isolation_level=None)
        locks.callback(lock.close)
        lock.execute('PRAGMA synchronous=FULL')
        lock.execute('CREATE TABLE IF NOT EXISTS chain_lock (id INTEGER PRIMARY KEY)')
        lock.execute('BEGIN IMMEDIATE')
        if all(admission):
            from BlindAdmission import EXPOSURE_BUSY, ExposureBusy, authorized, report_reservation
            from GapProgress import read
            from Records import digest

            # This process owns both the exposure reservation and publication to Knowledge.
            try:
                report = locks.enter_context(report_reservation(args, hold_writers=True))
            except ExposureBusy:
                return EXPOSURE_BUSY
            sys.path.insert(0, str(HERE))
            from PreflightBlindRule import check_candidate, preflight
            config = read(args.admission_config) if args.admission_config else None
            if config is not None and (digest(config) != args.admission_revision or Path(config['stop_marker']).exists()):
                raise ValueError('stopped or changed before sealed rule chain')
            checked = check_candidate(args, report, reader=config['intake']['reader'] if config is not None else None)
            locks.enter_context(authorized(original_hash, checked['verifier'], request['admission']))
        store = Store(args.store / 'Knowledge')
        try:
            store.suspend(rule['rule_id'], key)
        finally:
            store.db.close()
        gate = args.store / 'Gate' / rule['rule_id']
        history = gate / 'GateHistory.sqlite3'
        current = None
        if (gate / 'GateLock.sqlite3').exists():
            # A gate can outlive its killed chain. Its answer counts, so wait for it before calling it interrupted.
            running = sqlite3.connect(gate / 'GateLock.sqlite3', timeout=3600, isolation_level=None)
            try:
                running.execute('BEGIN IMMEDIATE')
                running.execute('ROLLBACK')
            finally:
                running.close()
        if history.exists():
            with sqlite3.connect(history) as db:
                initialized = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='history'").fetchone()
                row = db.execute('SELECT state FROM history WHERE id=1').fetchone() if initialized else None
                if row:
                    versions = load(row[0])['versions']
                    if not versions:
                        raise ValueError('empty gate history')
                    current = versions[-1] if versions[-1].get('operation_key') == key else None
        if current is None:
            cmd = [sys.executable, '-B', str(HERE / 'RuleGate.py'), 'evaluate', '--record', str(source), '--store', str(gate), '--operation-key', key, '--related', str(gate.parent)]
            if args.before:
                cmd += ['--baseline', str(args.before.resolve()), '--candidate', str(args.after.resolve())]
            if all(admission):
                from contextlib import redirect_stdout
                from io import StringIO
                from RuleGate import run
                output = StringIO()
                with redirect_stdout(output):
                    run(source, args.before.resolve() if args.before else None, args.after.resolve() if args.after else None,
                        gate, key, gate.parent)
                current = json.loads(output.getvalue())
            else:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode not in (0, 2, 3):
                    raise ValueError('gate failed: ' + result.stderr.strip())
                current = json.loads(result.stdout)
        if source.read_bytes() != raw or original.read_bytes() != original_raw:
            raise ValueError('knowledge record changed during chain')
        exchange = current.get('exchange')
        if exchange is None:
            if current.get('status') != 'held':
                raise ValueError('gate history lacks an exchange verdict')
            exchange = {'schema_version': 1, 'rule_id': rule['rule_id'], 'knowledge_sha256': request['record_sha256'],
                        'verdict': 'held', 'reasons': ['gate attempt interrupted before exchange publication'],
                        'evaluations': rule['evaluations'], 'write_rule': False, 'evidence_level': 'none'}
        verdict(exchange)
        if exchange['knowledge_sha256'] != request['record_sha256'] or exchange['rule_id'] != rule['rule_id']:
            raise ValueError('gate history names different knowledge')
        pause('gate')
        if all(admission):
            if config is not None and (read(args.admission_config) != config or Path(config['stop_marker']).exists()):
                raise ValueError('stopped or changed before verdict application')
            if preflight(args) != checked:
                raise ValueError('verifier evidence changed before verdict application')
        store = Store(args.store / 'Knowledge')
        try:
            identity = store.put(raw, 'candidate')
            store.put((json.dumps(exchange, sort_keys=True, allow_nan=False) + '\n').encode(), 'verdict', operation=key, gate=gate)
            pause('apply')
            try:
                found, _ = store.lookup(rule['family'], rule['conditions'], evidence_level=args.evidence_level)
                lookup = {'status': 'validated', 'knowledge_sha256': found}
            except ValueError as error:
                lookup = {'status': 'refused', 'reason': str(error)}
            pause('lookup')
        finally:
            store.db.close()
        print(json.dumps({'input_knowledge_sha256': original_hash, 'knowledge_sha256': identity, 'verdict': exchange, 'lookup': lookup}, sort_keys=True))
        if exchange['verdict'] == 'validated' and lookup['status'] != 'validated':
            return 3
        return {'validated': 0, 'contradicted': 2, 'held': 3}[exchange['verdict']]


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.SubprocessError) as error:
        sys.exit('rule chain refused: ' + str(error))
