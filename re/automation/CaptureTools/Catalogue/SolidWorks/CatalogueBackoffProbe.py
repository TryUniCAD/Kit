# SPDX-License-Identifier: MIT
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
from sys import _base_executable as binary
from time import monotonic,time

from CaptureTools.Catalogue.SolidWorks.CatalogueBackoff import record_backoff
from CaptureTools.Catalogue.SolidWorks.CatalogueCommitCapacity import CatalogueCommitCapacity
from CaptureTools.Catalogue.SolidWorks.DesktopRetryKind import DesktopRetryKind
from EncoderRoundTrip.DesktopProcess import DesktopProcess
from EncoderRoundTrip.DesktopSession import stop_owned


def recovery(capacity,root,name,reason,operation='author'):
    folder=root/name
    folder.mkdir()
    code='raise SystemExit(1)' if reason=='native_exit' else 'import time; time.sleep(20)'
    native=DesktopProcess([binary,'-c',code],root)
    if reason=='native_exit':
        assert native.wait(timeout=10)==1
    worker=run([binary,'-c',"import sys; sys.stderr.write('Owned SOLIDWORKS automation unavailable global_rot=0 owned_rot=580 rejected_calls=0 process_exited=False'); sys.exit(1)"],capture_output=True,timeout=10)
    life={'pid':native.pid,'phase':'first' if operation=='author' else 'second','operation':operation,
          'worker_exit_code':worker.returncode,'timed_out':False,'unexpected_native_exit':reason=='native_exit'}
    try:
        stop_owned(native,folder,life,capacity,representative=False,on_unconfirmed=capacity.block_launches)
        classified=DesktopRetryKind(life,worker.stderr.decode())
        assert classified==reason
        life['retry_kind']=classified
        decision=record_backoff(capacity,life)
        assert decision['reason']==reason and decision['operation']==operation
        assert life['exit_observed'] is True
        return decision
    finally:
        if native.poll() is None:
            native.kill()
            native.wait(timeout=10)
        native.close()


def prove(root):
    foreign=DesktopProcess([binary,'-c','import time; time.sleep(30)'],root)
    try:
        with CatalogueCommitCapacity(root,8,experimental=False) as capacity:
            first=recovery(capacity,root,'RegistrationFirst','owned_registration_timeout')
            assert first['delay_seconds']==0 and capacity.registration_timeouts==1
            second=recovery(capacity,root,'RegistrationSecond','owned_registration_timeout')
            assert second['delay_seconds']==3 and capacity.registration_timeouts==2
            assert capacity.limit()=='native_retry_cooldown'
            assert capacity.effective_ceiling(monotonic())==1
            launched=[]
            def launch():
                launched.append(monotonic())
                return (time(),DesktopProcess([binary,'-c','pass'],root)),0
            started=monotonic()
            def admit():
                with capacity.admit(launch,operation='author',file_count=2) as (_,process):
                    try:
                        capacity.track(process,'work')
                        process.wait(timeout=10)
                    finally:
                        capacity.untrack(process,representative=False)
                        process.close()
            with ThreadPoolExecutor(max_workers=1) as pool:
                pending=pool.submit(admit)
                pending.result(timeout=12)
            assert launched[0]-started>=2.0
            assert capacity.registration_timeouts==2 and capacity.clean_reopen_failures==0
            recovery(capacity,root,'AuthorCrash','native_exit')
            assert capacity.author_failures==1 and capacity.clean_reopen_failures==0
            recovery(capacity,root,'ReopenCrash','native_exit','reopen')
            assert capacity.clean_reopen_failures==1
            assert foreign.poll() is None
        assert capacity.summary['registration_timeouts']==2
    finally:
        if foreign.poll() is None:
            foreign.kill()
        foreign.wait(timeout=10)
        foreign.close()
