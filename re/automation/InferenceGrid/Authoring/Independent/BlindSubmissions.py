# SPDX-License-Identifier: MIT
"""Consume one owner-pinned blind verifier handoff before refreshing the reviewed roster."""
from argparse import Namespace
import json
import os
import sys
from pathlib import Path
from hashlib import sha256
import re

KEYS = {'record', 'record_sha256', 'evaluations', 'report', 'report_sha256', 'slot'}


def validate(intake):
    rows = intake['blind_submissions']
    knowledge = Path(intake['reader'].get('reviewed_rules', ''))
    exposure_store = intake.get('blind_exposure_store')
    if not isinstance(exposure_store, str) or not Path(exposure_store).is_absolute():
        raise ValueError('blind submissions require an absolute blind_exposure_store database')
    if (not knowledge.is_absolute() or knowledge.name != 'Knowledge'
            or not isinstance(rows, list) or not 1 <= len(rows) <= 64):
        raise ValueError('blind submissions require 1 to 64 pinned rows and the chain Knowledge directory')
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or set(row) != KEYS
                or any(not isinstance(value, str) or not value.strip() for value in row.values())
                or any(not Path(row[key]).is_absolute() for key in ('record', 'report', 'evaluations'))
                or any(not re.fullmatch('[a-f0-9]{64}', row[key]) for key in ('record_sha256', 'report_sha256'))
                or row['record_sha256'] in seen):
            raise ValueError('invalid or duplicate blind submission')
        seen.add(row['record_sha256'])


def next_row(intake):
    validate(intake)
    folder = Path(intake['reader']['reviewed_rules']).parent / 'BlindSubmissions'
    for row in intake['blind_submissions']:
        request = dict(row, exposure_store=intake['blind_exposure_store'])
        key = sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
        receipt = folder / (key + '.json')
        if not receipt.exists() and not (folder / (row['record_sha256'] + '.claim')).exists():
            return row, receipt
    return None


def process(config, expected, marker):
    from GapIntake import command
    from GapProgress import read
    from Records import digest

    intake = expected['intake']
    selected = next_row(intake)
    if not selected or marker.exists() or read(config) != expected:
        return
    row, receipt = selected
    command([sys.executable, '-B', str(Path(__file__).resolve()), str(Path(config).resolve()),
             digest(expected), row['record_sha256']], intake.get('timeout_seconds', 3600), stop=marker)


def consume(config, revision, identity):
    from GapProgress import atomic, read
    from Records import digest
    from GapIntake import ROOT
    from PreflightBlindRule import preflight, sealed_report
    from SubmitBlindRule import blind_record, submit
    from WorkingResume import Runner

    expected = read(config)
    if digest(expected) != revision:
        raise ValueError('gap settings changed before blind submission')
    marker = Path(expected['stop_marker']).resolve()
    intake = expected['intake']
    selected = next_row(intake)
    if not selected or selected[0]['record_sha256'] != identity or marker.exists():
        return
    row, receipt = selected
    reader = intake['reader']
    knowledge = Path(reader['reviewed_rules'])
    if knowledge.resolve(strict=True) != knowledge or not (knowledge / 'Knowledge.sqlite3').is_file():
        raise ValueError('blind submission requires an existing direct knowledge store')
    args = Namespace(**row, store=knowledge.parent, exposure_store=Path(intake['blind_exposure_store']))
    for name in ('record', 'evaluations', 'report'):
        setattr(args, name, Path(getattr(args, name)))
    log = dict(status='interrupted', stage='preflight', input_knowledge_sha256=args.record_sha256,
               report_sha256=args.report_sha256, slot=args.slot, revision=intake['revision'],
               exposure_store=str(args.exposure_store))
    receipt.parent.mkdir(exist_ok=True)
    if receipt.parent.resolve(strict=True) != receipt.parent:
        raise ValueError('redirected blind submission directory')
    if read(config) != expected or marker.exists():
        return
    try:
        with receipt.open('x', encoding='utf-8') as stream:
            json.dump(log, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        return
    try:
        Runner(ROOT, intake['revision'])
        Runner(Path(reader['root']), reader['revision'])
        rule = blind_record(args.record, args.record_sha256, args.evaluations.resolve(strict=True))
        if (rule['reader_revision'] != reader['revision']
                or Path(rule['reader_root']).resolve(strict=True) != Path(reader['root']).resolve(strict=True)):
            raise ValueError('blind candidate targets another intake reader')
        log['verification'] = preflight(args)
        if marker.exists() or read(config) != expected:
            raise ValueError('stopped or changed during verifier preflight')
        log['stage'] = 'qualification'
        with sealed_report(args, hold_writers=True):
            if marker.exists() or read(config) != expected:
                raise ValueError('stopped or changed before claiming submission')
            claim = receipt.with_name(args.record_sha256 + '.claim')
            with claim.open('x', encoding='utf-8') as stream:
                stream.write(receipt.name)
                stream.flush()
                os.fsync(stream.fileno())
            if marker.exists() or read(config) != expected:
                raise ValueError('stopped or changed before rule chain')
            log.update(status='held')
            submit(args, log)
    except Exception as error:
        log.update(status='held', reasons=[str(error)[:320] or type(error).__name__])
    atomic(receipt, log)


if __name__ == '__main__':
    consume(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
