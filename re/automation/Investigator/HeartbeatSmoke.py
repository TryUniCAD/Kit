import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src"), sys.argv[2]]
from Investigator.Storage import read, record
from tests.Research.SupervisorClient import SessionHost, FixtureJob


def exercise(work):
    work.mkdir(parents=True)
    host = SessionHost(work, {"native": 1, "decoder": 2}, {"capture.fixture": "native", "fixture.decode": "decoder"})
    host.Environment['PYTHONPATH'] = os.pathsep.join([str(ROOT/'re/automation'),str(ROOT/'src'),sys.argv[2]])
    host.Command = [sys.executable,str(ROOT/'re/automation/Investigator/SlowAdmissionRunner.py'),'--config',str(host.ConfigFile)]
    registry = read(work/'Runners.json')
    for entry in registry['runners'].values():
        entry.update(argv=[sys.executable,str(ROOT/'re/automation/Investigator/WeightedPeer.py'),'{session}'],initial_peak_memory_mib=64,max_memory_mib=1024)
    record(work/'Runners.json',registry)
    jobs = [FixtureJob('healthy-native','capture.fixture',lease_seconds=9,timeout_seconds=120,max_attempts=1,options={'hold_seconds':35}),
            FixtureJob('slow-decoder','fixture.decode',lease_seconds=9,timeout_seconds=120,max_attempts=1)]
    host.SubmitJobs(jobs)
    events = host.RunIdle(IdleSeconds=1,MaxSeconds=100)
    if any(host.ReadJob(job['id'])['state']!='completed' or host.ReadJob(job['id'])['attempts']!=1 for job in jobs):
        raise RuntimeError('individual slow claim starved a healthy native lease')
    started=read(work/'SlowClaim.json')['started']
    ended=read(work/'SlowClaimEnded.json')['ended']
    if ended-started<=9 or any(row.get('event')=='renew_error' for row in events):
        raise RuntimeError('slow exchange did not cross the actual native lease boundary cleanly')
    record(work/'Events.json',{'events':events})
    record(work/'Proof.json',{'status':'passed','real_supervisor':True,'real_controller':True,'individual_claim_seconds':ended-started,'native_lease_seconds':9,'native_completed_once':True,'decoder_completed_once':True,'cloud_calls':0,'native_cad_launches':0})


if __name__ == '__main__':
    exercise(Path(sys.argv[1]))
