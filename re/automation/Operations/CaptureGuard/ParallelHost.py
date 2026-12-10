import datetime
import hashlib
import json
import pathlib


def ReadHost(record):
    path = pathlib.Path(record['path'])
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != record['sha256']:
        raise ValueError('generated cohort host hash changed')
    host = json.loads(data)
    if host.get('verification_mode') != 'fresh_process':
        raise ValueError('generated cohort host must retain fresh_process')
    return path, host


def FailureEvidence(run):
    run = pathlib.Path(run)
    for root in (run / 'NativeAttempts', run / 'Catalogue/NativeAttempts'):
        if not root.exists():
            continue
        for schedule in sorted(root.glob('*/Capture/DesktopSchedule.json')):
            if schedule.is_symlink() or not schedule.resolve().is_relative_to(root.resolve()):
                raise ValueError('capture evidence escapes cohort')
            report = json.loads(schedule.read_bytes())
            if report.get('status') not in ('failed', 'partial', 'rejected'):
                continue
            for lifetime in sorted(schedule.parent.glob('*/Lifetime.json')):
                if lifetime.is_symlink() or not lifetime.resolve().is_relative_to(root.resolve()):
                    raise ValueError('phase evidence escapes cohort')
                raw = lifetime.read_bytes()
                life = json.loads(raw)
                if not life.get('failure') or life.get('attached') is not None:
                    continue
                reason = None
                if life.get('unexpected_native_exit'):
                    reason = 'native exit before attachment'
                elif life.get('retry_kind') == 'owned_registration_timeout':
                    reason = 'owned registration timeout'
                else:
                    log = lifetime.parent / 'Worker.log'
                    if log.exists():
                        if log.is_symlink() or not log.resolve().is_relative_to(root.resolve()):
                            raise ValueError('worker evidence escapes cohort')
                        text = log.read_text(errors='replace')
                        if 'Owned SOLIDWORKS automation unavailable' in text or 'attachment identity differs' in text:
                            reason = 'owned startup or attachment failure'
                if reason:
                    return dict(reason=reason, lifetime=str(lifetime), lifetime_sha256=hashlib.sha256(raw).hexdigest(), schedule=str(schedule), schedule_sha256=hashlib.sha256(schedule.read_bytes()).hexdigest())
    return None


class ParallelHost:
    def __init__(self, policy, directory):
        self.policy = policy
        self.receipt = pathlib.Path(directory) / 'ParallelHostFallback.json'
        self.fallback = json.loads(self.receipt.read_bytes()) if self.receipt.exists() else None
        _, serial = ReadHost(policy['serial'])
        _, reduced = ReadHost(policy['reduced'])
        _, parallel = ReadHost(policy['parallel'])
        if serial.get('desktop_workers') != 1 or reduced != dict(serial, desktop_workers=3) or parallel != dict(serial, desktop_workers=5):
            raise ValueError('host policy requires otherwise identical one three and five worker hosts')
        if serial.get('desktop_group_size') != 1 or serial.get('desktop_schedule') != 'staggered' or serial.get('desktop_oracle_wait_seconds') != 1800:
            raise ValueError('host policy must preserve group size and staggered bounded oracle admission')
        if self.fallback is not None and self.fallback['selected'] not in policy.values():
            raise ValueError('fallback receipt belongs to a different host policy')

    def observe(self, entries):
        current = self.policy['parallel'] if self.fallback is None else self.fallback['selected']
        if current == self.policy['serial']:
            return
        for entry in entries:
            if entry.get('generated_host') != current:
                continue
            evidence = FailureEvidence(entry['run'])
            if evidence is None:
                continue
            selected = self.policy['reduced'] if current == self.policy['parallel'] else self.policy['serial']
            receipt = dict(schema_version=2, cohort=entry['name'], at=datetime.datetime.now(datetime.timezone.utc).isoformat(), previous=current, selected=selected, evidence=evidence, incident_needs_repair=selected == self.policy['serial'], return_to_five='withheld until native recovery evidence exists', history=[] if self.fallback is None else [self.fallback])
            if self.receipt.exists():
                archive = self.receipt.with_name('ParallelHostFallback.' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ') + '.json')
                with archive.open('x') as output:
                    json.dump(self.fallback, output, indent=2)
            temporary = self.receipt.with_name('ParallelHostFallback.next.json')
            with temporary.open('x') as output:
                json.dump(receipt, output, indent=2)
                output.flush()
                import os
                os.fsync(output.fileno())
            temporary.replace(self.receipt)
            self.fallback = receipt
            return

    def select(self):
        record = self.policy['parallel'] if self.fallback is None else self.fallback['selected']
        path, _ = ReadHost(record)
        return path, dict(record)
