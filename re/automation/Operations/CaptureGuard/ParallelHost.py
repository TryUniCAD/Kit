import datetime
import hashlib
import json
import pathlib
import math

from MemoryAdmission import ProjectMemory


def ReadHost(record):
    path = pathlib.Path(record['path'])
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != record['sha256']:
        raise ValueError('generated cohort host hash changed')
    host = json.loads(data)
    if host.get('verification_mode') != 'fresh_process':
        raise ValueError('generated cohort host must retain fresh_process')
    return path, host


def FailureEvidence(run, observation_floor=None):
    run = pathlib.Path(run)
    for root in (run / 'NativeAttempts', run / 'Catalogue/NativeAttempts'):
        if not root.exists():
            continue
        for schedule in sorted(root.glob('*/Capture/DesktopSchedule.json')):
            if schedule.is_symlink() or not schedule.resolve().is_relative_to(root.resolve()):
                raise ValueError('capture evidence escapes cohort')
            report = json.loads(schedule.read_bytes())
            if observation_floor is not None:
                ended = report.get('ended')
                if type(ended) not in (int, float) or not math.isfinite(ended):
                    raise ValueError('failure schedule lacks recovery ordering evidence')
                if ended <= observation_floor:
                    continue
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
        if self.fallback is not None and self.fallback.get('kind') == 'measured_recovery':
            raw = self.receipt.read_bytes()
            archive = self.receipt.parent / 'ParallelHostTransitions'
            transition = archive / (hashlib.sha256(raw).hexdigest() + '.json')
            predecessor = archive / (self.fallback['previous_sha256'] + '.json')
            if archive.is_symlink() or archive.is_junction() or transition.is_symlink() or predecessor.is_symlink():
                raise ValueError('recovery history custody changed')
            prior = predecessor.read_bytes()
            if transition.read_bytes() != raw or hashlib.sha256(prior).hexdigest() != self.fallback['previous_sha256'] or json.loads(prior) != self.fallback['history'][0]:
                raise ValueError('append-only recovery history changed')
        _, serial = ReadHost(policy['serial'])
        _, reduced = ReadHost(policy['reduced'])
        _, parallel = ReadHost(policy['parallel'])
        if serial.get('desktop_workers') != 1 or reduced != dict(serial, desktop_workers=3) or parallel != dict(serial, desktop_workers=5):
            raise ValueError('host policy requires otherwise identical one three and five worker hosts')
        if serial.get('desktop_group_size') != 1 or serial.get('desktop_schedule') != 'staggered' or serial.get('desktop_oracle_wait_seconds') != 1800:
            raise ValueError('host policy must preserve group size and staggered bounded oracle admission')
        self.rungs = ['parallel', 'reduced', 'serial']
        if 'expanded' in policy:
            _, expanded = ReadHost(policy['expanded'])
            if expanded != dict(serial, desktop_workers=7):
                raise ValueError('seven worker host must otherwise match the existing host ladder')
            self.rungs.insert(0, 'expanded')
        if set(policy) != set(self.rungs):
            raise ValueError('unexpected host policy records')
        self.last_admission = None
        if self.fallback is not None and self.fallback['selected'] not in policy.values():
            raise ValueError('fallback receipt belongs to a different host policy')

    def observe(self, entries):
        current = self.policy[self.rungs[0]] if self.fallback is None else self.fallback['selected']
        if current == self.policy['serial']:
            return
        for entry in entries:
            actual = entry.get('generated_host')
            matching = next((name for name in self.rungs if self.policy[name] == actual), None)
            if matching is None or self.rungs.index(matching) < next(index for index, name in enumerate(self.rungs) if self.policy[name] == current):
                continue
            evidence = FailureEvidence(entry['run'], None if self.fallback is None else self.fallback.get('observation_floor'))
            if evidence is None:
                continue
            index = min(self.rungs.index(matching) + 1, len(self.rungs) - 1)
            selected = self.policy[self.rungs[index]]
            receipt = dict(schema_version=3, cohort=entry['name'], at=datetime.datetime.now(datetime.timezone.utc).isoformat(), previous=current, failed_host=actual, selected=selected, evidence=evidence, incident_needs_repair=selected == self.policy['serial'], return_to_five='withheld until native recovery evidence exists', automatic_promotion='withheld until measured native recovery evidence exists', history=[] if self.fallback is None else [self.fallback])
            if self.fallback is not None and 'observation_floor' in self.fallback:
                receipt['observation_floor'] = self.fallback['observation_floor']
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

    def select(self, *, free_memory_bytes=None, budget=None):
        record = self.policy[self.rungs[0]] if self.fallback is None else self.fallback['selected']
        if 'expanded' in self.policy:
            if budget is None or free_memory_bytes is None:
                raise ValueError('seven worker policy requires measured live memory admission')
            start = next(index for index, name in enumerate(self.rungs) if self.policy[name] == record)
            candidates = []
            for name in self.rungs[start:]:
                if name == 'serial' and record != self.policy['serial']:
                    continue
                _, host = ReadHost(self.policy[name])
                decision = ProjectMemory(free_memory_bytes, host['desktop_workers'], budget)
                candidates.append(dict(decision, host=self.policy[name]))
                if decision['admitted']:
                    self.last_admission = dict(decision, selected=self.policy[name], candidates=candidates,
                                               failure_ceiling=record, reason='highest affordable rung within recorded startup failure ceiling')
                    return ReadHost(self.policy[name])[0], dict(self.policy[name])
            self.last_admission = dict(selected=None, candidates=candidates, failure_ceiling=record,
                                       reason='no permitted rung preserves the six GiB reserve')
            return None, None
        path, _ = ReadHost(record)
        return path, dict(record)
