import collections
import datetime
import hashlib
import json
import pathlib

from HostJournal import CommitHost
from HostRecovery import JobKey, KnownRetry
from KnownWer import ReadRegular, Record


def ReclassifyHost(host, record):
    if Record(record['path']) != record or host.fallback is None:
        raise ValueError('reclassification receipt changed or lacks a predecessor')
    request = json.loads(ReadRegular(record['path']))
    previous = hashlib.sha256(ReadRegular(host.receipt)).hexdigest()
    if (request.get('kind') != 'historical_host_reclassification' or request.get('previous_sha256') != previous
            or not request.get('owner') or not request.get('reason') or not request.get('drops')):
        raise ValueError('reclassification must bind the current unchanged history and review owner')
    chain = []
    node = host.fallback
    while node:
        if node.get('kind') in ('clean_batch_recovery', 'measured_recovery', 'historical_host_reclassification'):
            raise ValueError('historical reclassification is a one time installation operation before recovery')
        evidence = node.get('evidence', {})
        if evidence.get('lifetime_sha256'):
            chain.append(node)
        history = node.get('history', [])
        node = history[0] if history else None
    drops = {node['evidence']['lifetime_sha256']: node for node in chain}
    validated = []
    seen = set()
    for candidate in request['drops']:
        pin = candidate['lifetime']['sha256']
        if pin not in drops or pin in seen:
            raise ValueError('reclassification names an unknown or duplicate historical drop')
        seen.add(pin)
        original = drops[pin]['evidence']
        for item in (candidate['lifetime'], candidate['schedule'], candidate['report'], candidate['event']):
            if Record(item['path']) != item:
                raise ValueError('reclassification evidence changed')
        if candidate['schedule']['sha256'] != original['schedule_sha256']:
            raise ValueError('historical schedule copy differs from original drop')
        path = pathlib.Path(candidate['lifetime']['path'])
        if path.parent.parent / 'DesktopSchedule.json' != pathlib.Path(candidate['schedule']['path']):
            raise ValueError('historical retry roster has the wrong schedule owner')
        life = json.loads(ReadRegular(path))
        counts = collections.Counter()
        for sibling in path.parent.parent.glob('*/Lifetime.json'):
            other = json.loads(ReadRegular(sibling))
            if other.get('failure') and other.get('attached') is None:
                counts[JobKey(path.parent.parent, other)] += 1
        prior_roots, prior_events = host.wer_roots, host.event_files
        try:
            host.wer_roots = [pathlib.Path(candidate['report']['path']).parent.parent]
            host.event_files = [candidate['event']['path']]
            match = KnownRetry(host, path.parent.parent, path, life, counts, dict(crashed_jobs=[]))
        finally:
            host.wer_roots, host.event_files = prior_roots, prior_events
        if match is None or match['report']['sha256'] != candidate['report']['sha256']:
            raise ValueError('historical drop lacks an exact WER bound successful single retry')
        validated.append(dict(original=original, cohort=drops[pin]['cohort'], kind='known_signature_retry', proof=match))
    effective = host.policy[host.rungs[0]]
    incident = False
    for node in reversed(chain):
        if node['evidence']['lifetime_sha256'] in seen:
            continue
        failed = node.get('failed_host', node.get('previous'))
        index = next(i for i, name in enumerate(host.rungs) if host.policy[name] == failed)
        target = host.policy[host.rungs[min(index+1, len(host.rungs)-1)]]
        current_index = next(i for i, name in enumerate(host.rungs) if host.policy[name] == effective)
        target_index = next(i for i, name in enumerate(host.rungs) if host.policy[name] == target)
        effective = host.policy[host.rungs[max(current_index, target_index)]]
        incident |= effective == host.policy['serial']
    if effective != host.policy['serial']:
        effective = host.policy['reduced']
    receipt = dict(schema_version=3, kind='historical_host_reclassification', selected=effective,
        previous=host.fallback['selected'], incident_needs_repair=incident, reclassification_receipt=record,
        at=datetime.datetime.now(datetime.timezone.utc).isoformat(), reclassified_drops=validated,
        repair_receipt=record if not incident else None, history=[host.fallback],
        return_to_five='withheld until native recovery evidence exists',
        automatic_promotion='bounded to three after repair receipt and 12 clean batches')
    CommitHost(host, receipt)
    return receipt
