import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

COMPARATOR = Path(__file__).with_name('CompareDecisionPair.py')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical(value) + b'\n')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    checks = []
    with tempfile.TemporaryDirectory(prefix='decision-comparison-') as tmp:
        root = Path(tmp)
        source = digest('synthetic source')
        basis = {'gap': 'synthetic-gap', 'decision': 'identify_class', 'recipe': None, 'phase': None, 'reader_revision': 'a' * 40, 'rule_sha256': None, 'sources': [source], 'experiment': digest({}), 'evidence': digest({'synthetic': True})}
        decision = {'schema_version': 1, 'gap': basis['gap'], 'gap_status': 'open', 'decision': basis['decision'], 'stage': 'synthetic-stage', 'owner': 'synthetic-owner', 'status': 'unresolved', 'summary': 'unknown', 'finding': {'records': []}, 'reader_revision': basis['reader_revision'], 'sources': [source], 'refused': [], 'captures': [digest('capture before')], 'tools': {'worker': digest('tool before')}, 'capture_authorized': False, 'native_acceptance': 'not_established'}
        files = {}
        records = {}
        for side in ('before', 'after'):
            record = json.loads(json.dumps(decision))
            if side == 'after':
                record.update(status='resolved', summary='identified', finding={'records': ['synthetic']}, captures=[digest('capture after')], tools={'worker': digest('tool after')})
            fingerprint = digest('fingerprint ' + side)
            dependencies = digest('dependencies ' + side)
            job_basis = dict(basis, worker=digest([fingerprint, dependencies]))
            job = 'gap-' + digest(job_basis)
            manifest = {'basis': job_basis, 'job': job, 'fingerprint': fingerprint, 'dependencies': dependencies}
            decision_path = root / side / 'Decision.json'
            decision_pin = put(decision_path, record)
            result = {'job': job, 'outcome': 'waiting_evidence' if side == 'before' else 'completed', 'reason': 'synthetic', 'evidence': [{'path': 'Decision.json', 'sha256': decision_pin}]}
            records[side] = {'decision': record, 'manifest': manifest, 'result': result}
            files[side + '-decision'] = (decision_path, decision_pin)
            for kind, value in (('manifest', manifest), ('result', result)):
                path = root / side / (kind + '.json')
                files[side + '-' + kind] = (path, put(path, value))

        def invoke(name, changes=None, extra=(), omit=()):
            values = dict(files)
            values.update(changes or {})
            args = [arg for label, (path, pin) in values.items() if label not in omit for arg in ('--' + label, str(path), '--' + label + '-sha256', pin)]
            output = root / (name + '.json')
            before = {str(p): p.read_bytes() for p, _ in files.values()}
            process = subprocess.run([sys.executable, '-B', str(COMPARATOR), *args, *extra, '--output', str(output)], capture_output=True, text=True, timeout=30)
            assert before == {str(p): p.read_bytes() for p, _ in files.values()}, name + ': input mutation'
            return process, output

        proc, output = invoke('valid')
        assert proc.returncode == 0, (proc.stdout, proc.stderr)
        report = json.loads(output.read_text(encoding='utf-8'))
        assert report['observed']['status'] == ['unresolved', 'resolved']
        assert 'refusal_diagnostic_changes' not in report['observed']
        assert report['observed']['finding_changed'] and report['observed']['captures_changed']
        assert report['observed']['captures'] == [records[s]['decision']['captures'] for s in ('before', 'after')]
        assert len(set(report['job_ids'])) == 2
        assert report['repair_credit'] is False and report['closure_established'] is False
        assert report['capture_authorized'] is False and report['native_acceptance'] == 'not_established'
        checks.append('changed captures and diagnostic, distinct jobs, no credit, no mutation')

        def folder_pair(name, refusals, after_refusals=None):
            changes = {}
            for side, original in records.items():
                sample = json.loads(json.dumps(original))
                manifest = sample['manifest']
                manifest['basis']['decision'] = 'read_folder_record'
                manifest['job'] = sample['result']['job'] = 'gap-' + digest(manifest['basis'])
                record = sample['decision']
                record.update(decision='read_folder_record', finding={'records': [{'sha256': source}]})
                if side == 'before' or after_refusals is not None:
                    record.update(sources=[], finding={'records': []}, status='unresolved',
                                  refused=refusals if side == 'before' else after_refusals)
                    sample['result']['outcome'] = 'waiting_evidence'
                for kind in ('decision', 'manifest', 'result'):
                    path = root / name / side / (kind + '.json')
                    pin = put(path, sample[kind])
                    changes[side + '-' + kind] = (path, pin)
                    if kind == 'decision':
                        sample['result']['evidence'][0]['sha256'] = pin
            return invoke(name, changes)

        refusal = dict(sha256=source, reason='read stopped', error='ValueError', feature=None)
        proc, out = folder_pair('retry', [refusal])
        assert proc.returncode == 0, proc.stderr
        compared = json.loads(out.read_bytes())
        assert compared['observed']['sources'] == [[], [source]]
        assert compared['observed']['refused'] == [[refusal], []]
        assert compared['observed']['refusal_diagnostic_changes'] == {
            source: {'before_sha256': digest(refusal), 'after_sha256': None}}
        assert compared['repair_credit'] is False and compared['closure_established'] is False
        replay = dict(refusal, manager_pair={'status': 'diagnostic_only', 'manager_end': 1562})
        for label, after in [('unchanged', refusal), ('replayed', replay)]:
            proc, out = folder_pair(label, [refusal], [after])
            assert proc.returncode == 0, proc.stderr
            compared = json.loads(out.read_bytes())
            observed = compared['observed']
            assert observed['finding_changed'] is False
            assert observed['refusal_diagnostics_changed'] is (after != refusal)
            delta = {source: {'before_sha256': digest(refusal), 'after_sha256': digest(after)}}
            assert observed['refusal_diagnostic_changes'] == (delta if after != refusal else {})
            assert compared['repair_credit'] is False and compared['closure_established'] is False
        checks.append('unchanged, updated and cleared folder refusals distinguished by source')
        for index, invalid in enumerate(([], [refusal, refusal], [dict(refusal, sha256=digest('other'))],
                                         [dict(sha256=source, reason='no admission')])):
            proc, out = folder_pair('invalid-folder-' + str(index), invalid)
            assert proc.returncode == 2 and not out.exists(), proc.stderr
        checks.append('failed folder read compared, incomplete or invalid rosters refused')

        manifest = json.loads(json.dumps(records['before']['manifest']))
        manifest['dependencies'] = digest('changed dependency only')
        manifest['basis']['worker'] = digest([manifest['fingerprint'], manifest['dependencies']])
        manifest['job'] = 'gap-' + digest(manifest['basis'])
        result = json.loads(json.dumps(records['before']['result']))
        result['job'] = manifest['job']
        dep_manifest = root / 'dependency-manifest.json'
        dep_result = root / 'dependency-result.json'
        changes = {'after-decision': files['before-decision'], 'after-manifest': (dep_manifest, put(dep_manifest, manifest)), 'after-result': (dep_result, put(dep_result, result))}
        proc, out = invoke('dependency-only', changes)
        assert proc.returncode == 2 and 'worker fingerprints must be distinct' in proc.stderr and not out.exists(), proc.stderr
        checks.append('dependency-only change refused')

        for label in files:
            path, pin = files[label]
            proc, out = invoke('stale-' + label, {label: (path, '0' * 64)})
            assert proc.returncode == 2 and 'input pin mismatch' in proc.stderr and not out.exists(), (label, proc.stderr)
        checks.append('all six stale pins refused')
        proc, out = invoke('missing-file', {'after-result': (root / 'absent.json', '0' * 64)})
        assert proc.returncode == 2 and not out.exists(), proc.stderr
        proc, out = invoke('missing-argument', omit=('after-result',))
        assert proc.returncode == 2 and not out.exists(), proc.stderr
        proc, out = invoke('unknown-argument', extra=('--unknown-input', 'synthetic'))
        assert proc.returncode == 2 and not out.exists(), proc.stderr
        checks.append('missing file, missing argument and unknown argument refused')
        original = output.read_bytes()
        proc, out = invoke('valid')
        assert proc.returncode == 2 and output.read_bytes() == original
        checks.append('existing output preserved')
    print(json.dumps({'scope': 'synthetic metadata process smoke only', 'checks': checks}, indent=2))


if __name__ == '__main__':
    main()
