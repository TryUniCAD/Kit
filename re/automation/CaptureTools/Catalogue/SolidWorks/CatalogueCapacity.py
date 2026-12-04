# SPDX-License-Identifier: MIT
from contextlib import contextmanager
import json
from threading import local
from time import monotonic

from EncoderRoundTrip.DesktopCapacity import DesktopCapacity,SAMPLE_SECONDS
from NativeAcceptance.Records import WriteJson


class CatalogueCapacity(DesktopCapacity):
    def __init__(self,output,ceiling,*,enabled=True):
        super().__init__(output,ceiling)
        self.phase_enabled=enabled
        self.phase_requests=local()
        self.phase_intents={}
        self.phase_window_until=0.0
        self.phase_window_seconds=2*SAMPLE_SECONDS
        self.phase_prepare_seconds=5*SAMPLE_SECONDS
        self.phase_reopen_burst=0
        self.phase_grants={"author":0,"reopen":0}
        self.phase_blocked=0
        self.phase_max_pending=0
        self.phase_stream=None

    def __enter__(self):
        self.phase_stream=(self.output/'PhaseScheduling.jsonl').open('x',encoding='utf-8')
        try:
            return super().__enter__()
        except BaseException:
            self.phase_stream.close()
            raise

    def __exit__(self,*failure):
        try:
            return super().__exit__(*failure)
        finally:
            try:
                WriteJson(self.output/'PhaseScheduling.json',{
                    'enabled':self.phase_enabled,'priority_window_seconds':self.phase_window_seconds,
                    'preparing_intent_seconds':self.phase_prepare_seconds,'maximum_reopen_burst':2,
                    'grants':self.phase_grants,'priority_blocked_decisions':self.phase_blocked,
                    'maximum_pending_intents':self.phase_max_pending,
                    'remaining_intents':list(self.phase_intents),
                })
            finally:
                self.phase_stream.close()

    def phase_event(self,kind,key,**fields):
        if self.phase_stream is not None:
            self.phase_stream.write(json.dumps({'elapsed_seconds':round(monotonic()-self.time_started,6),
                'event':kind,'group':key,**fields},separators=(',',':'))+'\n')
            self.phase_stream.flush()

    def phase_finished(self,manifest,phase,succeeded):
        if not self.phase_enabled:
            return
        key=str(manifest)
        with self.condition:
            now=monotonic()
            if phase=='first' and succeeded or phase=='second' and not succeeded:
                self.phase_intents[key]={'ready':False,'prepare_until':now+self.phase_prepare_seconds}
                self.phase_max_pending=max(self.phase_max_pending,len(self.phase_intents))
                self.phase_event('announced',key,phase=phase)
            if self.phase_intents:
                self.phase_window_until=now+self.phase_window_seconds
            self.phase_event('owned_exit',key,phase=phase,succeeded=succeeded)
            self.condition.notify_all()

    def phase_ready(self,manifest):
        if not self.phase_enabled:
            return
        key=str(manifest)
        with self.condition:
            if key not in self.phase_intents:
                raise ValueError('fresh verifier has no author-exit intent')
            self.phase_intents[key]['ready']=True
            self.phase_window_until=monotonic()+self.phase_window_seconds
            self.phase_event('ready',key)
            self.condition.notify_all()

    def phase_cancel(self,manifest):
        key=str(manifest)
        with self.condition:
            if self.phase_intents.pop(key,None) is not None:
                self.phase_event('cancelled',key)
                self.condition.notify_all()

    def limit(self,memory=None,*,workload=('measure',1)):
        reason=super().limit(memory,workload=workload)
        request=getattr(self.phase_requests,'request',None)
        if reason is not None or not self.phase_enabled or request is None:
            return reason
        now=monotonic()
        if now>=self.phase_window_until:
            return None
        head=next((key for key,value in self.phase_intents.items()
            if value['ready'] or now<value['prepare_until']),None)
        if head is None:
            return None
        authors=any(operation=='author' and count for (operation,_),count in self.waiting_workloads.items())
        prefer_author=self.phase_reopen_burst>=2 and authors
        key,phase=request
        blocked=(phase=='first' and not prefer_author) or (phase=='second' and (prefer_author or key!=head))
        if blocked:
            self.phase_blocked+=1
            self.phase_event('priority_wait',key,phase=phase,head=head,prefer_author=bool(prefer_author))
            return 'ready_phase'
        return None

    @contextmanager
    def admit_phase(self,manifest,phase,launch,*,file_count):
        key=str(manifest)
        if phase=='second':
            self.phase_ready(manifest)
        else:
            self.phase_cancel(manifest)
        self.phase_requests.request=(key,phase)
        operation='author' if phase=='first' else 'reopen'
        try:
            with super().admit(launch,operation=operation,file_count=file_count) as launched:
                with self.condition:
                    if phase=='second':
                        self.phase_intents.pop(key,None)
                        self.phase_reopen_burst+=1
                    else:
                        self.phase_reopen_burst=0
                    if self.phase_intents:
                        self.phase_window_until=monotonic()+self.phase_window_seconds
                    self.phase_grants[operation]+=1
                    self.phase_event('admitted',key,phase=phase,pid=launched[1].pid)
                    self.condition.notify_all()
                yield launched
        finally:
            self.phase_requests.request=None
