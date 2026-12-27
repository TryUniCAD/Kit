# SPDX-License-Identifier: MIT
"""Submit a pinned owner record to the blind rule chain and check intake eligibility."""
import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tarfile

from ReviewedRuleRoster import freeze
from RuleContract import HEX, evaluation, load, record, require, requires_admission, rule_hashes, sha, verdict
from RunRuleChain import HERE, ROOT


def blind_record(path, identity, directory, *, bindings=None):
    raw = path.read_bytes()
    require(HEX.fullmatch(identity) and sha(raw) == identity, 'owner record SHA-256 differs')
    rule = record(load(raw))
    refs = [ref for ref in rule['evaluations'] if ref['role'] == 'validation']
    require(refs, 'owner record has no validation evaluation')
    implementations = rule_hashes(rule['implementation'], rule['reader_revision'])
    for ref in refs:
        evidence_path = (ROOT / ref['path']).resolve(strict=True)
        require(evidence_path.parent == directory, 'validation evaluation is outside the supplied directory')
        raw = evidence_path.read_bytes()
        require(sha(raw) == ref['sha256'], 'validation evaluation SHA-256 differs')
        evidence = evaluation(load(raw))
        if bindings is not None and requires_admission(rule['rule_id'], evidence):
            bindings.append(evidence.get('verifier'))
        require(evidence['role'] == 'validation' and evidence['validation_evidence'] == 'blind',
                'every validation evaluation must declare blind evidence')
        require(all(evidence[key] == rule[key] for key in ('rule_id', 'family', 'implementation', 'reader_revision'))
                and evidence['rule_sha256'] in implementations, 'validation evaluation names another rule')
    return rule


def submit(args, report):
    source = args.record.resolve(strict=True)
    directory = args.evaluations.resolve(strict=True)
    identity = args.record_sha256
    rule = blind_record(source, identity, directory)
    report.update(rule_id=rule['rule_id'], family=rule['family'], reader_revision=rule['reader_revision'],
                  stage='chain')
    store = args.store.resolve()
    command = [sys.executable, '-B', str(HERE / 'RunRuleChain.py'), '--record', str(source),
               '--record-sha256', identity, '--evaluations', str(directory), '--store', str(store),
               '--evidence-level', 'blind']
    sealed = getattr(args, 'exposure_store', None) is not None
    if sealed:
        from BlindAdmission import EXPOSURE_BUSY, ExposureBusy

        for name in ('exposure_store', 'report', 'report_sha256', 'slot', 'admission_config', 'admission_revision'):
            if getattr(args, name, None) is None: continue
            command += ['--' + name.replace('_', '-'), str(getattr(args, name))]
    run = subprocess.run(command, capture_output=True, encoding='utf-8', errors='replace')
    if sealed and run.returncode == EXPOSURE_BUSY:
        raise ExposureBusy('exposure ledger is busy')
    require(run.returncode in (0, 2, 3) and run.stdout.strip(),
            run.stderr.strip() or 'rule chain returned no verdict, exit ' + str(run.returncode))
    result = load(run.stdout)
    decision = verdict(result['verdict'])
    require(result['input_knowledge_sha256'] == result['knowledge_sha256'] == decision['knowledge_sha256'] == identity
            and decision['rule_id'] == rule['rule_id'], 'rule chain returned a different candidate')
    report['knowledge_sha256'] = identity
    lookup = result['lookup']
    if run.returncode != 0:
        report['status'] = 'contradicted' if run.returncode == 2 and decision['verdict'] == 'contradicted' else 'held'
        report['reasons'] = decision['reasons'] + ([lookup['reason']] if lookup.get('reason') else [])
        if not report['reasons']:
            report['reasons'] = ['rule chain did not accept the blind candidate']
        return 2 if report['status'] == 'contradicted' else 3
    require(decision['verdict'] == 'validated' and decision['evidence_level'] == 'blind'
            and lookup['status'] == 'validated' and lookup['knowledge_sha256'] == identity,
            'blind lookup did not validate the exact candidate')

    report['stage'] = 'roster'
    roster = freeze(store / 'Knowledge', rule['reader_root'], rule['reader_revision'])
    report['reviewed_roster_sha256'] = roster['sha256']
    entry = next((entry for entry in roster['rules'] if entry['knowledge_sha256'] == identity
                  and entry['rule_id'] == rule['rule_id'] and entry['family'] == rule['family']), None)
    if entry is None:
        reasons = [entry['reason'] for entry in roster['held'] if entry['knowledge_sha256'] == identity]
        report['reasons'] = reasons or ['exact candidate is absent from the reviewed rule roster']
        return 3
    report.update(status='ready_for_intake', reviewed_rule=entry)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--record', required=True, type=Path)
    parser.add_argument('--record-sha256', required=True)
    parser.add_argument('--evaluations', required=True, type=Path)
    parser.add_argument('--store', required=True, type=Path, help='reuse this durable rule-chain location across attempts')
    parser.add_argument('--report', type=Path)
    parser.add_argument('--report-sha256')
    parser.add_argument('--slot')
    parser.add_argument('--exposure-store', type=Path)
    args = parser.parse_args()
    report = dict(status='held', stage='preflight', input_knowledge_sha256=args.record_sha256)
    try:
        bindings = []
        blind_record(args.record, args.record_sha256, args.evaluations.resolve(strict=True), bindings=bindings)
        inputs = (args.report, args.report_sha256, args.slot, args.exposure_store)
        if bindings or any(value is not None for value in inputs):
            require(all(inputs), 'verifier-backed submission requires report, report digest, slot and exposure store')
            from PreflightBlindRule import preflight
            report['verification'] = preflight(args)
            code = submit(args, report)
        else:
            code = submit(args, report)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error,
            tarfile.TarError, OverflowError, RecursionError, subprocess.SubprocessError) as error:
        report.update(status='held', reasons=[str(error) or type(error).__name__])
        code = 3
    print(json.dumps(report, sort_keys=True))
    return code


if __name__ == '__main__':
    sys.exit(main())
