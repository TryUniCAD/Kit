import collections
import datetime
import hashlib
import json
import math
import pathlib
import time

from HostJournal import CommitHost, Publish
from KnownWer import MatchWer, ReadRegular, Record


def FailureRows(capture):
    rows = []
    for path in sorted(capture.glob('*/Lifetime.json')):
        raw = ReadRegular(path)
        life = json.loads(raw)
        if not life.get('failure') or life.get('attached') is not None:
            continue
        reason = None
        if life.get('unexpected_native_exit'):
            reason = 'native exit before attachment'
        elif life.get('retry_kind') == 'owned_registration_timeout':
            reason = 'owned registration timeout'
        else:
            log = path.parent / 'Worker.log'
            if log.exists():
                text = ReadRegular(log).decode(errors='replace')
                if 'Owned SOLIDWORKS automation unavailable' in text or 'attachment identity differs' in text:
                    reason = 'owned startup or attachment failure'
        if reason:
            rows.append((path, life, dict(reason=reason, lifetime=str(path), lifetime_sha256=hashlib.sha256(raw).hexdigest())))
    return rows


def JobKey(capture, life):
    return str(capture) + ':' + str(life.get('manifest_sha256')) + ':' + str(life.get('phase'))


def KnownRetry(host, capture, path, life, counts, progress):
    key = JobKey(capture, life)
    if (counts[key] != 1 or key in progress['crashed_jobs'] or not life.get('unexpected_native_exit')
            or life.get('exit_observed') is not True or life.get('timed_out') or life.get('resource_stop')
            or not life.get('manifest_sha256') or not life.get('phase')):
        return None
    successes = []
    for retry in sorted(capture.glob('*/Lifetime.json')):
        other = json.loads(ReadRegular(retry))
        if (retry != path and other.get('manifest_sha256') == life['manifest_sha256']
                and other.get('phase') == life['phase'] and not other.get('failure')
                and other.get('attached') is not None and other.get('exit_observed') is True
                and type(other.get('started')) in (int, float) and type(life.get('ended')) in (int, float)
                and other['started'] > life['ended'] and other.get('pid') != life.get('pid')):
            successes.append(Record(retry))
    if len(successes) != 1:
        return None
    match = MatchWer(life, host.receipt.parent, roots=host.wer_roots, event_files=host.event_files)
    return None if match is None else dict(match, retry=successes[0])


def Transition(host, entry, selected, evidence, kind, floor=None):
    current = host.policy[host.rungs[0]] if host.fallback is None else host.fallback['selected']
    receipt = dict(schema_version=3, kind=kind, cohort=entry['name'],
        at=datetime.datetime.now(datetime.timezone.utc).isoformat(), previous=current,
        failed_host=entry.get('generated_host'), selected=selected, evidence=evidence,
        incident_needs_repair=(host.fallback or {}).get('incident_needs_repair', False) or selected == host.policy['serial'] and kind == 'qualifying_exit',
        return_to_five='withheld until native recovery evidence exists',
        automatic_promotion='bounded to three after repair receipt and 12 clean batches',
        history=[] if host.fallback is None else [host.fallback])
    if host.fallback is not None and 'observation_floor' in host.fallback:
        receipt['observation_floor'] = host.fallback['observation_floor']
    if host.fallback is not None and 'repair_receipt' in host.fallback:
        receipt['repair_receipt'] = host.fallback['repair_receipt']
    if floor is not None:
        receipt['observation_floor'] = floor
    if kind == 'qualifying_exit' and host.receipt.exists():
        archive = host.receipt.with_name('ParallelHostFallback.' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ') + '.json')
        with archive.open('xb') as output:
            output.write(ReadRegular(host.receipt))
    CommitHost(host, receipt)


def PriorFailures(fallback):
    found = set()
    while fallback is not None:
        evidence = fallback.get('evidence', {})
        if 'lifetime_sha256' in evidence and 'lifetime' in evidence:
            found.add(evidence['lifetime'] + '#' + evidence['lifetime_sha256'])
        found.update(evidence.get('handled_lifetimes', []))
        history = fallback.get('history', [])
        fallback = history[0] if history else None
    return found


def ObserveHost(host, entries):
    current = host.policy[host.rungs[0]] if host.fallback is None else host.fallback['selected']
    progress_path = host.receipt.with_name('ParallelHostProgress.json')
    if progress_path.exists():
        raw_progress = ReadRegular(progress_path)
        progress = json.loads(raw_progress)
    else:
        raw_progress = None
        progress = dict(schema_version=1, selected=current, activated=time.time(), clean_batches=[],
                        handled_lifetimes=[], crashed_jobs=[], last_ended=0)
    if progress['selected'] != current:
        progress.update(selected=current, clean_batches=[], activated=time.time())
    handled = set(progress['handled_lifetimes']) | PriorFailures(host.fallback)
    changed = raw_progress is None
    schedules = []
    for entry in entries:
        if entry.get('historical') or entry.get('generated_host') not in host.policy.values():
            continue
        run = pathlib.Path(entry['run']).absolute()
        for root in (run / 'NativeAttempts', run / 'Catalogue/NativeAttempts'):
            for schedule in root.glob('*/Capture/DesktopSchedule.json'):
                raw = ReadRegular(schedule)
                report = json.loads(raw)
                ended = report.get('ended')
                order = ended if type(ended) in (int, float) and math.isfinite(ended) else 0
                schedules.append((order, str(schedule), entry, schedule, raw, report))
    for order, _, entry, schedule, raw, report in sorted(schedules, key=lambda row: (row[0], row[1])):
        current = host.policy[host.rungs[0]] if host.fallback is None else host.fallback['selected']
        actual = entry['generated_host']
        actual_index = next(i for i, name in enumerate(host.rungs) if host.policy[name] == actual)
        current_index = next(i for i, name in enumerate(host.rungs) if host.policy[name] == current)
        if actual_index < current_index:
            continue
        floor = (host.fallback or {}).get('observation_floor')
        if floor is not None and (not order or order <= floor):
            continue
        rows = FailureRows(schedule.parent)
        counts = collections.Counter(JobKey(schedule.parent, life) for _, life, _ in rows)
        fresh = [(path, life, evidence) for path, life, evidence in rows
                 if evidence['lifetime'] + '#' + evidence['lifetime_sha256'] not in handled]
        if fresh:
            qualified = []
            known = []
            for path, life, evidence in fresh:
                match = KnownRetry(host, schedule.parent, path, life, counts, progress)
                evidence.update(schedule=str(schedule), schedule_sha256=hashlib.sha256(raw).hexdigest())
                if match is None:
                    qualified.append(evidence)
                else:
                    known.append(dict(evidence, wer=match))
            pins = [evidence['lifetime'] + '#' + evidence['lifetime_sha256'] for _, _, evidence in fresh]
            if qualified:
                selected = host.policy[host.rungs[min(actual_index + 1, len(host.rungs)-1)]]
                evidence = dict(qualified[0], handled_lifetimes=pins, known_signature_retries=known)
                Transition(host, entry, selected, evidence, 'qualifying_exit')
                progress.update(selected=selected, activated=time.time())
            else:
                evidence = dict(known[0], handled_lifetimes=pins, known_signature_retries=known)
                Transition(host, entry, current, evidence, 'known_signature_retry')
            progress['clean_batches'] = []
            progress['crashed_jobs'].extend(JobKey(schedule.parent, life) for _, life, _ in fresh)
            handled.update(pins)
            progress['handled_lifetimes'] = sorted(handled)
            changed = True
        if rows:
            continue
        if actual != current or not order or order <= progress['activated'] or order <= progress['last_ended']:
            continue
        progress['last_ended'] = order
        changed = True
        if (report.get('status') != 'completed' or report.get('rejected_cases') != {}
                or report.get('checkpoint_cases_reused', 0) != 0):
            progress['clean_batches'] = []
            continue
        lives = [json.loads(ReadRegular(path)) for path in schedule.parent.glob('*/Lifetime.json')]
        if not lives or any(life.get('failure') or life.get('attached') is None or life.get('exit_observed') is not True for life in lives):
            progress['clean_batches'] = []
            changed = True
            continue
        progress['clean_batches'].append(dict(path=str(schedule), sha256=hashlib.sha256(raw).hexdigest(), ended=order,
            lifetimes=[Record(path) for path in sorted(schedule.parent.glob('*/Lifetime.json'))]))
        changed = True
        if (len(progress['clean_batches']) >= 12 and current == host.policy['serial']
                and host.fallback is not None and host.fallback.get('incident_needs_repair') is False):
            evidence = dict(required_batches=12, clean_batches=progress['clean_batches'],
                            repair_receipt=host.fallback.get('repair_receipt'))
            if evidence['repair_receipt'] is None:
                continue
            for batch in evidence['clean_batches']:
                for item in [batch, *batch['lifetimes']]:
                    if Record(item['path'])['sha256'] != item['sha256']:
                        raise ValueError('clean recovery evidence changed')
            Transition(host, entry, host.policy['reduced'], evidence, 'clean_batch_recovery', floor=order)
            progress.update(selected=host.policy['reduced'], clean_batches=[], activated=time.time())
    if changed:
        Publish(progress_path, progress, expected=None if raw_progress is None else hashlib.sha256(raw_progress).hexdigest())


def RepairHost(host, record):
    if host.fallback is None or not host.fallback.get('incident_needs_repair'):
        raise ValueError('no serial incident awaits a repair receipt')
    if Record(record['path']) != record:
        raise ValueError('repair receipt changed')
    repair = json.loads(ReadRegular(record['path']))
    previous = hashlib.sha256(ReadRegular(host.receipt)).hexdigest()
    if (repair.get('kind') != 'host_incident_repair' or repair.get('previous_sha256') != previous
            or not repair.get('owner') or not repair.get('reason') or not repair.get('evidence')):
        raise ValueError('repair receipt must bind the current incident and retained evidence')
    for item in repair['evidence']:
        if Record(item['path']) != item:
            raise ValueError('repair evidence changed')
    receipt = dict(host.fallback, kind='recorded_incident_repair', incident_needs_repair=False,
                   repair_receipt=record, history=[host.fallback],
                   at=datetime.datetime.now(datetime.timezone.utc).isoformat())
    CommitHost(host, receipt)
    progress_path = host.receipt.with_name('ParallelHostProgress.json')
    if progress_path.exists():
        raw = ReadRegular(progress_path)
        progress = json.loads(raw)
        progress.update(clean_batches=[], activated=time.time())
        Publish(progress_path, progress, expected=hashlib.sha256(raw).hexdigest())
    return receipt
