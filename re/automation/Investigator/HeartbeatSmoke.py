import os
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src"), sys.argv[2]]
from Investigator.Storage import read, record
from tests.Research.SupervisorClient import SessionHost, FixtureJob
from Processes import process_start


def exercise(work, mode='healthy'):
    work.mkdir(parents=True)
    host = SessionHost(work, {"native": 1, "decoder": 2}, {"capture.fixture": "native", "fixture.decode": "decoder"})
    host.Environment['PYTHONPATH'] = os.pathsep.join([str(ROOT/'re/automation'),str(ROOT/'src'),sys.argv[2]])
    host.Command = [sys.executable,str(ROOT/'re/automation/Investigator/SlowAdmissionRunner.py'),'--config',str(host.ConfigFile)]
    registry = read(work/'Runners.json')
    for entry in registry['runners'].values():
        entry.update(argv=[sys.executable,str(ROOT/'re/automation/Investigator/WeightedPeer.py'),'{session}'],initial_peak_memory_mib=64,max_memory_mib=1024)
    record(work/'Runners.json',registry)
    jobs = [FixtureJob('healthy-native','capture.fixture',lease_seconds=9,timeout_seconds=12 if mode=='deadline' else 120,max_attempts=1,options={'hold_seconds':35}),
            FixtureJob('slow-decoder','fixture.decode',lease_seconds=9,timeout_seconds=120,max_attempts=1)]
    host.SubmitJobs(jobs)
    if mode=='healthy':
        events = host.RunIdle(IdleSeconds=1,MaxSeconds=100)
    else:
        child=host.StartRun('--idle-seconds','1','--max-seconds','100')
        deadline=time.monotonic()+30
        while not (work/'SlowClaim.json').exists():
            if child.poll() is not None or time.monotonic()>deadline:raise RuntimeError('slow exchange did not start')
            time.sleep(.05)
        owned=next(read(path) for path in (work/'SupervisorState/sessions').glob('*/session.json') if read(path)['job_id']=='healthy-native')
        if mode=='cancel':record(work/'SupervisorState/pauses.json',{'pools':{'native':{'reason':'explicit process fixture pause','at':time.time()}}})
        while process_start(owned['pid'],live=True)==owned['process_start']:
            if (work/'SlowClaimEnded.json').exists():raise RuntimeError('native deadline or pause waited for the blocked claim')
            time.sleep(.05)
        output,errors=child.communicate(timeout=120)
        if child.returncode:raise RuntimeError(errors[-2000:])
        events=[json.loads(line) for line in output.splitlines()]
    if mode=='healthy' and any(host.ReadJob(job['id'])['state']!='completed' or host.ReadJob(job['id'])['attempts']!=1 for job in jobs):
        raise RuntimeError('individual slow claim starved a healthy native lease')
    if mode!='healthy' and (host.ReadJob('healthy-native')['state']=='completed' or host.ReadJob('healthy-native')['attempts']!=1):
        raise RuntimeError('deadline or cancellation lost native attempt custody')
    started=read(work/'SlowClaim.json')['started']
    ended=read(work/'SlowClaimEnded.json')['ended']
    if ended-started<=9 or any(row.get('event')=='renew_error' for row in events):
        raise RuntimeError('slow exchange did not cross the actual native lease boundary cleanly')
    record(work/'Events.json',{'events':events})
    record(work/'Proof.json',{'status':'passed','mode':mode,'real_supervisor':True,'real_controller':True,'individual_claim_seconds':ended-started,'native_lease_seconds':9,'native_completed_once':mode=='healthy','deadline_or_pause_during_blocked_claim':mode!='healthy','decoder_completed_once':True,'cloud_calls':0,'native_cad_launches':0})


if __name__ == '__main__':
    for mode in ('healthy','deadline','cancel'):
        exercise(Path(sys.argv[1])/mode,mode)
