import hashlib
import json
import pathlib
import subprocess
import sys

from CaptureAdmission import Publish, Reports, Snapshot
from VariantAcceptance import VariantAcceptance


class AutoGate:
    def __init__(self, directory, deployment, host_policy=None):
        self.directory = pathlib.Path(directory)
        self.path = self.directory / 'VariantAcceptance.json'
        self.acceptance = VariantAcceptance(json.loads(self.path.read_bytes()) if self.path.exists() else None)
        self.canaries = deployment.get('native_canaries', [])
        self.host_policy = host_policy
        self.events = self.acceptance.record.setdefault('events', [])
        self.canary_states = self.acceptance.record.setdefault('canary_states', {})

    def save(self):
        temporary = self.path.with_suffix('.next.json')
        temporary.write_text(json.dumps(self.acceptance.record, indent=2))
        temporary.replace(self.path)

    def eligible(self, variant, source):
        if variant == 'P05':
            return False
        if variant == 'revolve-cut':
            return any(row['accepted'] and row['source'] == source and variant in row['variants'] for row in self.acceptance.record['canaries'])
        return self.acceptance.eligible(variant, source)

    def managed(self, entry):
        return entry.get('capture_gate') is True and not entry.get('historical')

    def observe(self, entries):
        for entry in entries:
            if entry.get('historical') and not entry.get('acceptance_evidence'):
                continue
            snapshot = Snapshot(entry['run'])
            for report in Reports(entry['run'], snapshot):
                self.acceptance.observe(report)
        self.save()

    def dominated(self, entry, snapshot):
        plan = json.loads((pathlib.Path(entry['run']) / 'AuthoringPlan.json').read_bytes())
        submissions = json.loads((pathlib.Path(entry['run']) / 'AuthoringSubmissions.json').read_bytes())['submissions']
        pending = set(snapshot['pending'])
        samples = {sample for row in submissions if pending.intersection(row['capture']) for sample in row['samples']}
        variants = [plan['samples'][sample]['case']['recipe'] for sample in samples]
        rejected = sum(not self.eligible(variant, entry['source_pin']) for variant in variants)
        return bool(variants) and rejected * 2 > len(variants)

    def boundary(self, entries, native_running, admission_ready=True):
        managed = [entry for entry in entries if self.managed(entry)]
        snapshots = {entry['name']: Snapshot(entry['run']) for entry in managed}
        for entry in managed:
            for report in Reports(entry['run'], snapshots[entry['name']]):
                self.acceptance.observe(report)
        self.save()
        due = [row for row in self.canaries if row['id'] not in self.canary_states]
        switching = [entry for entry in managed if not entry.get('superseded') and self.dominated(entry, snapshots[entry['name']])]
        held = bool(due or switching or any(value.get('status') == 'running' for value in self.canary_states.values()))
        for entry in managed:
            status = 'superseded' if entry.get('superseded') else 'verification' if held else 'capture'
            Publish(entry['run'], status, snapshots[entry['name']], 'native verification or variant acceptance boundary')
        if native_running or any(row['open_attempts'] for row in snapshots.values()):
            return False
        if switching:
            for entry in switching:
                entry.update(superseded=True, settled=True, superseded_reason='queued cases majority excluded by recorded native acceptance', historical_resume='sealed source/config/ledger retained; explicit admission required')
                Publish(entry['run'], 'superseded', snapshots[entry['name']], entry['superseded_reason'])
                self.events.append(dict(kind='superseded', cohort=entry['name'], source=entry['source_pin']))
            self.save()
            return True
        if due and admission_ready:
            self.run_canary(due[0])
        return False

    def run_canary(self, configuration):
        configuration = dict(configuration)
        if self.host_policy is not None:
            path, selected = self.host_policy.select()
            configuration.update(host=str(path), host_sha256=selected['sha256'])
        identity = configuration['id']
        if not configuration['fix_pins'] or any(subprocess.run(['git', '-C', configuration['source_root'], 'merge-base', '--is-ancestor', fix, configuration['source_pin']], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode for fix in configuration['fix_pins']):
            raise ValueError('canary source does not contain every declared fix pin')
        output = pathlib.Path(configuration['output'])
        output.mkdir()
        config_path = output / 'Canary.json'
        config_path.write_text(json.dumps(configuration, indent=2))
        self.canary_states[identity] = dict(status='running', source=configuration['source_pin'], output=str(output))
        self.save()
        with (output / 'stdout.log').open('xb') as stdout, (output / 'stderr.log').open('xb') as stderr:
            result = subprocess.run([sys.executable, '-B', str(pathlib.Path(__file__).with_name('CanaryWorker.py')), str(config_path)], stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr)
        report_path = output / 'Reports.json'
        reports = json.loads(report_path.read_bytes()) if report_path.exists() else []
        evidence = dict(exit_code=result.returncode, report_sha256=hashlib.sha256(report_path.read_bytes()).hexdigest() if report_path.exists() else None)
        receipt = self.acceptance.canary(configuration['source_pin'], configuration['variants'], reports if result.returncode == 0 else [], evidence)
        self.canary_states[identity] = dict(status='completed', **receipt)
        self.save()
