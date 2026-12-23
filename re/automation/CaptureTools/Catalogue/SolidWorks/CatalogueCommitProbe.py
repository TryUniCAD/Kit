# SPDX-License-Identifier: MIT
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic,sleep,time

from CaptureTools.Catalogue.SolidWorks.CatalogueCommitCapacity import CatalogueCommitCapacity
from EncoderRoundTrip.DesktopCapacity import MEMORY_RESERVE,memory_status,startup_estimates,workload_key
from EncoderRoundTrip.DesktopProcess import DesktopProcess
from EncoderRoundTrip.DesktopSession import stop_owned
from ApplicationWorkers.WindowsIdentity import creation_time
from CaptureTools.Catalogue.SolidWorks.DesktopCatalogue import StopCatalogueWorker
import win32job


def binary():
    return getattr(sys,'_base_executable',sys.executable)


def peer(root,size,limit=None):
    return DesktopProcess([binary(),'-c',f'import time; x=bytearray({size}*1024*1024); time.sleep(0.5)'],
        root,commit_limit_bytes=limit)


def phase(capacity,root,name,size,*,startup_gap=False,stronger_limit=None):
    manifest=root/name
    def launch():
        limit=capacity.native_commit_limit()
        if stronger_limit is not None:
            assert limit is not None and 0<stronger_limit<=limit
            limit=stronger_limit
        return (time(),peer(root,size,limit)),0
    began=monotonic()
    folder=root/(name+'-'+str(time()).replace('.',''))
    folder.mkdir()
    resource=None
    with capacity.admit_phase(manifest,'first',launch,file_count=2) as (_,process):
        life={'pid':process.pid,'process_commit_limit_bytes':process.commit_limit_bytes}
        try:
            life['created']=creation_time(process.handle)
            if startup_gap:
                assert process.commit_limit_bytes is not None
                assert process.commit_limit_bytes>=startup_estimates(workload_key('author',2))[1]-4096
                limits=win32job.QueryInformationJobObject(process.job,win32job.JobObjectExtendedLimitInformation)
                assert limits['ProcessMemoryLimit']==process.commit_limit_bytes
                assert limits['BasicLimitInformation']['LimitFlags'] & win32job.JOB_OBJECT_LIMIT_PROCESS_MEMORY
                capacity.sample()
                with capacity.condition:
                    assert process.pid not in capacity.processes
                    assert capacity.pending_work()[3]>=process.commit_limit_bytes
                with ThreadPoolExecutor(max_workers=1) as pool:
                    estimate=pool.submit(capacity.estimate,workload_key('author',2)).result()
                assert estimate[1]>=math.ceil(capacity.all_commit_peaks[workload_key('author',2)]*1.25)
            capacity.track(process,'work')
            while process.poll() is None:
                capacity.sample()
                resource=capacity.resource_failure(process)
                if resource is not None:
                    break
                sleep(.05)
            code=process.poll()
            resource=capacity.resource_failure(process,failed=code not in (None,0)) or resource
        finally:
            if resource is not None:
                life['resource_stop']=resource
            stop_owned(process,folder,life,capacity,representative=resource is None and process.poll()==0,
                on_unconfirmed=capacity.block_launches)
        capacity.phase_finished(manifest,'first',resource is None and code==0)
    assert life['exit_observed'] is True
    capacity.phase_cancel(manifest)
    return life,resource,monotonic()-began


def learning(root,experimental):
    with CatalogueCommitCapacity(root,2,experimental=experimental) as capacity:
        for index in range(3):
            life,resource,_=phase(capacity,root,'Warm'+str(index),16)
            assert resource is None and life['process_commit_limit_bytes'] is None
        key=workload_key('author',2)
        assert len(capacity.profiles[key].completed)==3
        if not experimental:
            life,resource,_=phase(capacity,root,'Default',256)
            assert resource is None and life['process_commit_limit_bytes'] is None
            return
        life,resource,_=phase(capacity,root,'Gap',16,startup_gap=True)
        assert resource is None
        successful=len(capacity.profiles[key].completed)
        unknown,resource,_=phase(capacity,root,'Unknown',-1)
        assert resource is None and unknown['exit_code']==1 and 'resource_stop' not in unknown
        assert str(root/'Unknown') in capacity.conservative_groups
        assert len(capacity.profiles[key].completed)==successful
        assert 'conservative_after_unknown_failure' in (root/'PhaseScheduling.jsonl').read_text()
        life,resource,failed_seconds=phase(capacity,root,'Retry',256,stronger_limit=128*1024*1024)
        assert resource is not None and resource['reason']=='process_commit_limit'
        assert resource['events'][0]['pid']==life['pid']
        assert resource['conservative_retry'] is True and failed_seconds>0
        assert str(root/'Retry') in capacity.conservative_groups
        assert life['process_commit_limit_bytes'] is not None
        first_peak=capacity.all_commit_peaks[key]
        retry,resource,retry_seconds=phase(capacity,root,'Retry',256)
        assert resource is None and retry['process_commit_limit_bytes'] is None and retry_seconds>0
        assert retry['pid']!=life['pid'] and capacity.all_commit_peaks[key]>=first_peak
        assert capacity.estimate(key)[1]>=math.ceil(capacity.all_commit_peaks[key]*1.25)


def pressure(root):
    snapshot=memory_status()
    stronger=max(snapshot['total_physical_bytes'],snapshot['commit_limit_bytes'])+MEMORY_RESERVE
    with CatalogueCommitCapacity(root,2,experimental=True,pressure_reserve_bytes=stronger) as capacity:
        foreign=DesktopProcess([binary(),'-c','import time; time.sleep(15)'],root)
        worker=None
        processes=[]
        try:
            with capacity.condition:
                for name in ('Older','Younger'):
                    context=capacity.admit_phase(root/name,'first',lambda:((time(),DesktopProcess(
                        [binary(),'-c','import time; time.sleep(15)'],root)),0),file_count=2)
                    _,process=context.__enter__()
                    processes.append((name,process,context))
                    capacity.track(process,'work')
                capacity.sample()
            older,younger=processes
            assert capacity.resource_failure(older[1]) is None
            reason=capacity.resource_failure(younger[1])
            assert reason is not None and reason['reason']=='host_pressure'
            worker=DesktopProcess([binary(),'-c','import time; time.sleep(15)'],root)
            capacity.track(worker,'worker')
            began=monotonic()
            StopCatalogueWorker(worker,capacity)
            assert worker.returncode is not None and monotonic()-began<3
            worker=None
            folder=root/'PressureStop'
            folder.mkdir()
            life={'pid':younger[1].pid,'resource_stop':reason}
            stop_owned(younger[1],folder,life,capacity,on_unconfirmed=capacity.block_launches)
            assert life['exit_observed'] is True and life['forced_stop'] is True
            assert older[1].poll() is None and foreign.poll() is None
            processes.pop()
            younger[2].__exit__(None,None,None)
        finally:
            StopCatalogueWorker(worker,capacity)
            for name,process,context in reversed(processes):
                folder=root/name
                folder.mkdir()
                stop_owned(process,folder,{},capacity,on_unconfirmed=capacity.block_launches)
                context.__exit__(None,None,None)
            if foreign.poll() is None:
                foreign.kill()
            foreign.wait(10)
            foreign.close()


def main():
    mode={'Learn':'Learn','Default':'Default','Pressure':'Pressure','Retry':'Retry'}[sys.argv[1]]
    with TemporaryDirectory(prefix='CommitProbe') as temporary:
        root=Path(temporary)
        if mode=='Retry':
            from CaptureTools.Catalogue.SolidWorks.CatalogueBackoffProbe import prove
            prove(root)
        elif mode=='Pressure':
            pressure(root)
        else:
            learning(root,mode=='Learn')
        report=json.loads((root/'CommitExperiment.json').read_text())
        assert report['pressure_reserve_bytes']>=MEMORY_RESERVE
        print(json.dumps({'mode':mode,'policy':report}))


if __name__=='__main__':
    main()
