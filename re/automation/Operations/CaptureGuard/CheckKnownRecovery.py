import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import time

from KnownWer import Record
from ParallelHost import ParallelHost


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))
    return Record(path)


def policy_at(directory):
    directory.mkdir(parents=True)
    policy = {}
    for name, count in (('serial', 1), ('reduced', 3), ('parallel', 5)):
        path = directory / (name + '.json')
        policy[name] = write(path, dict(desktop_workers=count, desktop_group_size=1,
            desktop_schedule='staggered', desktop_oracle_wait_seconds=1800, verification_mode='fresh_process'))
    return policy


def batch(directory, policy, *, rung='reduced', fail=True, known=True, retry=True, repeated=False,
          no_wer=False, wrong_time=False, serial=False):
    stamp = time.time()
    capture = directory / 'NativeAttempts/job/Capture'
    capture.mkdir(parents=True)
    pid = 12345
    created = int((stamp + 11644473600) * 10000000)
    life = dict(pid=pid, created=created, phase='first', manifest_sha256='manifest', started=stamp-.1,
        ended=stamp+.1, exit_observed=True, attached=stamp if not fail else None)
    if fail:
        life.update(failure='startup rejected', unexpected_native_exit=True)
    write(capture/'first/Lifetime.json', life)
    if retry:
        write(capture/'retry/Lifetime.json', dict(life, pid=54321, created=created+20000000,
            started=stamp+1, ended=stamp+2, attached=stamp+1.1, failure=None, unexpected_native_exit=False))
    if repeated:
        write(capture/'repeat/Lifetime.json', dict(life, pid=33333, created=created+10000000, started=stamp+.2, ended=stamp+.3))
    report_path = directory/'WER/AppCrash_SLDWORKS.exe_fixture/Report.wer'
    report_path.parent.mkdir(parents=True)
    report_path.write_text('\n'.join(['ReportIdentifier=report-id', 'IntegratorReportIdentifier=linked-id',
        'EventTime='+str(created), 'Sig[0].Name=Application Name', 'Sig[0].Value=SLDWORKS.exe',
        'Sig[1].Name=Application Version', 'Sig[1].Value=34.4.1.1011',
        'Sig[2].Name=Fault Module Name', 'Sig[2].Value='+('sldappu.dll' if known else 'other.dll'),
        'Sig[3].Name=Exception Code', 'Sig[3].Value=c0000005',
        'Sig[4].Name=Exception Offset', 'Sig[4].Value=0000000000651a84']))
    fields = dict(AppName='SLDWORKS.exe', AppVersion='34.4.1.1011', ModuleName='sldappu.dll',
        ExceptionCode='c0000005', FaultingOffset='651a84', ProcessId=hex(pid),
        ProcessCreationTime=hex(created+1 if wrong_time else created), IntegratorReportId='linked-id')
    event = directory/'Event.xml'
    event.write_text('<Events><Event><EventData>'+''.join('<Data Name="'+k+'">'+v+'</Data>' for k,v in fields.items())+'</EventData></Event></Events>')
    write(capture/'DesktopSchedule.json', dict(status='completed' if not fail else 'failed', rejected_cases={},
        started=stamp-.2, ended=time.time()+3, cases=1))
    return (dict(name=directory.name, run=str(directory), generated_host=policy['serial' if serial else rung]),
            [directory/'MissingWER' if no_wer else directory/'WER'], [event])


def fresh(name, **options):
    directory = root/name
    policy = policy_at(directory)
    write(directory/'ParallelHostFallback.json', dict(schema_version=3, selected=policy['reduced'],
        incident_needs_repair=False, history=[]))
    entry, wer, events = batch(directory/'Run', policy, **options)
    host = ParallelHost(policy, directory, wer_roots=wer, event_files=events)
    return directory, policy, entry, host


def reload(host):
    return ParallelHost(host.policy, host.receipt.parent, wer_roots=host.wer_roots, event_files=host.event_files)


def serial_host(name, incident=True):
    directory = root/name
    policy = policy_at(directory)
    write(directory/'ParallelHostFallback.json', dict(schema_version=3, selected=policy['serial'],
        incident_needs_repair=incident, history=[]))
    host = ParallelHost(policy, directory, wer_roots=[], event_files=[])
    return directory, policy, host


def repair(host):
    directory = host.receipt.parent
    evidence = write(directory/'FixEvidence.json', dict(result='process fixture only'))
    receipt = write(directory/'Repair.json', dict(kind='host_incident_repair', owner='test-process',
        reason='fixture repair acknowledgement', previous_sha256=Record(host.receipt)['sha256'], evidence=[evidence]))
    host.repair(receipt)
    return receipt


def clean_batches(directory, policy, count):
    entries = []
    for index in range(count):
        entry, _, _ = batch(directory/('Batch'+str(index)), policy, fail=False, retry=False, serial=True)
        schedule = pathlib.Path(entry['run'])/'NativeAttempts/job/Capture/DesktopSchedule.json'
        value = json.loads(schedule.read_bytes())
        value['ended'] = time.time()
        write(schedule, value)
        entries.append(entry)
    return entries


root = pathlib.Path(sys.argv[1]).absolute()
root.mkdir()
passed = []
for name, options, expected in (
    ('Known', {}, 'reduced'), ('Unknown', dict(known=False), 'serial'),
    ('Missing', dict(no_wer=True), 'serial'), ('Repeated', dict(repeated=True), 'serial'),
    ('FailedRetry', dict(retry=False), 'serial'), ('WrongCreation', dict(wrong_time=True), 'serial')):
    directory, policy, entry, host = fresh(name, **options)
    host.observe([entry])
    assert host.fallback['selected'] == policy[expected], (name, host.fallback)
    if name == 'Known':
        assert host.fallback['kind'] == 'known_signature_retry'
        assert host.fallback['evidence']['wer']['report']['sha256']
        original = host.receipt.read_bytes()
        host = reload(host)
        host.observe([entry])
        assert host.receipt.read_bytes() == original
    else:
        assert host.fallback['incident_needs_repair']
    assert reload(host).fallback == host.fallback
    passed.append(name)

directory, policy, host = serial_host('Promotion')
prior = host.receipt.read_bytes()
repair(host)
host.observe([])
entries = clean_batches(directory/'Clean', policy, 12)
host.observe(entries[:11])
assert host.fallback['selected'] == policy['serial']
assert len(json.loads((directory/'ParallelHostProgress.json').read_bytes())['clean_batches']) == 11
host = reload(host)
host.observe(entries)
assert host.fallback['selected'] == policy['reduced']
assert host.fallback['kind'] == 'clean_batch_recovery'
assert len(host.fallback['evidence']['clean_batches']) == 12
assert any(p.read_bytes() == prior for p in (directory/'ParallelHostFallbackJournal').glob('*.json'))
host.observe(entries)
assert host.fallback['selected'] == policy['reduced']
passed.extend(['CleanThreshold', 'RestartAndNoDoubleCount', 'NoRiseBeyondThree'])
entry, _, _ = batch(directory/'AfterRise', policy, known=False)
schedule = pathlib.Path(entry['run'])/'NativeAttempts/job/Capture/DesktopSchedule.json'
value=json.loads(schedule.read_bytes())
value['ended'] = time.time()+4
write(schedule,value)
host.observe([entry])
assert host.fallback['selected'] == policy['serial'] and host.fallback['incident_needs_repair']
passed.append('ExitAfterRise')

directory, policy, host = serial_host('Incident')
host.observe([])
entries = clean_batches(directory/'Clean', policy, 12)
host.observe(entries)
assert host.fallback['selected'] == policy['serial'] and host.fallback['incident_needs_repair']
passed.append('IncidentBlocks')
directory, policy, host = serial_host('NoReceipt', incident=False)
host.observe([])
host.observe(clean_batches(directory/'Clean', policy, 12))
assert host.fallback['selected'] == policy['serial']
passed.append('RepairReceiptRequired')

directory, policy, host = serial_host('BrokenStreak')
repair(host)
host.observe([])
entries = clean_batches(directory/'Clean', policy, 12)
path=pathlib.Path(entries[5]['run'])/'NativeAttempts/job/Capture/DesktopSchedule.json'
value=json.loads(path.read_bytes()); value['status']='rejected'; write(path,value)
host.observe(entries)
assert host.fallback['selected'] == policy['serial']
assert len(json.loads((directory/'ParallelHostProgress.json').read_bytes())['clean_batches']) == 6
passed.append('RejectedBatchBreaksStreak')

directory, policy, entry, host = fresh('TamperedReport')
path=host.wer_roots[0]/'AppCrash_SLDWORKS.exe_fixture/Report.wer'
path.write_text(path.read_text().replace('34.4.1.1011','34.4.1.1012'))
host.observe([entry]); assert host.fallback['selected'] == policy['serial']
passed.append('ExactVersionRequired')

if len(sys.argv)>2:
    source = pathlib.Path(sys.argv[2])
    original = source.read_bytes()
    live = root/'LiveCopy'; live.mkdir()
    shutil.copyfile(source, live/'ParallelHostFallback.json')
    value=json.loads(original)
    policy=json.loads(pathlib.Path(sys.argv[3]).read_bytes())['generated_host_policy']
    host=ParallelHost(policy, live)
    assert host.fallback == value
    assert (live/'ParallelHostFallback.json').read_bytes() == original
    assert source.read_bytes() == original
    print('passed current live schema three receipt read-only copy load and byte preservation')
    if len(sys.argv)>4:
        proposal=json.loads(pathlib.Path(sys.argv[4]).read_bytes())
        proposal['previous_sha256']=Record(live/'ParallelHostFallback.json')['sha256']
        request=write(live/'Reclassification.json',proposal)
        host.reclassify(request)
        assert host.fallback['selected'] == policy['reduced']
        assert host.fallback['incident_needs_repair'] is False
        assert host.fallback['history'][0] == value
        assert source.read_bytes() == original
        print('passed current live read-only history reclassification effective workers three with original incident retained')
else:
    directory, policy, host=serial_host('LegacyLoad')
    original=host.receipt.read_bytes()
    assert reload(host).receipt.read_bytes()==original
passed.append('LegacyLoad')

for name, repeated, missing, expected in (
        ('Historical',False,False,'reduced'),('HistoricalRepeated',True,False,None),
        ('HistoricalMissing',False,True,None)):
    directory,policy,entry,host=fresh(name,repeated=repeated)
    capture=pathlib.Path(entry['run'])/'NativeAttempts/job/Capture'
    life_record=Record(capture/'first/Lifetime.json')
    drop=dict(schema_version=3,cohort='PriorDrop',selected=policy['serial'],failed_host=policy['reduced'],
        incident_needs_repair=True,evidence=dict(lifetime=life_record['path'],lifetime_sha256=life_record['sha256'],
        schedule=str(capture/'DesktopSchedule.json'),schedule_sha256=Record(capture/'DesktopSchedule.json')['sha256']),history=[])
    original=json.dumps(drop,indent=2).encode()
    host.receipt.write_bytes(original)
    host=reload(host)
    report=Record(host.wer_roots[0]/'AppCrash_SLDWORKS.exe_fixture/Report.wer')
    request=write(directory/'Reclassify.json',dict(kind='historical_host_reclassification',owner='test-owner',
        reason='reviewed historical retry',previous_sha256=Record(host.receipt)['sha256'],
        drops=[dict(lifetime=life_record,schedule=Record(capture/'DesktopSchedule.json'),
            report=report,event=Record(host.event_files[0]))]))
    if missing:
        pathlib.Path(report['path']).write_text('missing signature')
    try:
        host.reclassify(request)
    except ValueError:
        assert expected is None
        assert host.receipt.read_bytes()==original
    else:
        assert host.fallback['selected']==policy[expected]
        assert host.fallback['history'][0]==drop
        assert any(p.read_bytes()==original for p in (directory/'ParallelHostFallbackJournal').glob('*.json'))
        assert not host.fallback['incident_needs_repair']
    passed.append(name)
assert len(passed)==18,passed
print('passed 18 filesystem recovery scenarios: '+', '.join(passed))
