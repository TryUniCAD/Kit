# SPDX-License-Identifier: MIT
import json
from os import environ
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from time import monotonic,sleep

from EncoderRoundTrip.DesktopProcess import DesktopProcess

ROOT=Path(__file__).resolve().parents[6]
SHELL=Path(environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
PEER=Path(__file__).with_name('OpenLogPeer.ps1')


def command(mode,root,*extra):
    return [str(SHELL),'-NoProfile','-NonInteractive','-STA','-File',str(PEER),'-Mode',mode,'-Directory',str(root),*extra]


def wait_for(predicate,processes):
    deadline=monotonic()+15
    while not predicate():
        if any(process.poll() is not None for process in processes):
            raise AssertionError('owned telemetry peer exited before synchronization')
        if monotonic()>deadline:
            raise TimeoutError('owned telemetry peer synchronization exceeded deadline')
        sleep(.02)


def prove(root):
    compiled=run(command('Compile',root,'-SourceRoot',str(ROOT)),cwd=ROOT,capture_output=True,timeout=40)
    assert compiled.returncode==0,compiled.stdout+compiled.stderr
    target=root/'open-attempts.jsonl'
    target.write_bytes(b'{"sentinel":true}\n')
    peers=[]
    logs=[]
    try:
        for producer in range(8):
            log=(root/f'Writer{producer}.log').open('wb')
            logs.append(log)
            peers.append(DesktopProcess(command('Write',root,'-Producer',str(producer)),root,stdout=log))
        wait_for(lambda:all((root/f'Ready{producer}').exists() for producer in range(8)),peers)
        (root/'Start').write_text('start')
        for process in peers:
            assert process.wait(timeout=20)==0
        data=target.read_bytes()
        assert not data.startswith(b'\xef\xbb\xbf')
        records=[json.loads(line) for line in data.decode('utf-8').splitlines()]
        first_record=records.pop(0)
        assert first_record=={'sentinel':True}
        assert len(records)==640
        assert {(row['producer'],row['ordinal']) for row in records}=={(producer,ordinal) for producer in range(8) for ordinal in range(80)}
        for producer in range(8):
            assert [row['ordinal'] for row in records if row['producer']==producer]==list(range(80))
        assert all(row['payload']=='λ漢'*512 for row in records)
        for process in peers:
            process.close()
        peers=[]
        holder_log=(root/'Holder.log').open('wb')
        logs.append(holder_log)
        holder=DesktopProcess(command('Hold',root),root,stdout=holder_log)
        peers.append(holder)
        wait_for(lambda:(root/'Held').exists(),peers)
        failure_log=(root/'Denied.log').open('wb')
        logs.append(failure_log)
        denied=DesktopProcess(command('Write',root,'-Producer','99','-Count','1'),root,stdout=failure_log)
        peers.append(denied)
        assert denied.wait(timeout=10)!=0
        failure=json.loads((root/'Failure99.json').read_text())
        assert failure['type']=='System.IO.IOException'
        assert (root/'Cleanup99').read_text()=='closed'
        assert not any(root.glob('Cleanup[0-7]'))
        primary_log=(root/'Primary.log').open('wb')
        logs.append(primary_log)
        primary=DesktopProcess(command('Write',root,'-Producer','100','-Count','1','-PrimaryFailure'),root,stdout=primary_log)
        peers.append(primary)
        assert primary.wait(timeout=10)!=0
        aggregate=json.loads((root/'Failure100.json').read_text())
        assert aggregate['type']=='System.AggregateException'
        assert aggregate['inner_types']==['System.InvalidOperationException','System.IO.IOException']
        assert aggregate['inner_messages'][0]=='native fixture primary failure'
        assert not (root/'Cleanup100').exists()
        combined_log=(root/'CombinedFailure.log').open('wb')
        logs.append(combined_log)
        combined=DesktopProcess(command('Write',root,'-Producer','103','-Count','1','-PrimaryCleanupFailure'),root,stdout=combined_log)
        peers.append(combined)
        assert combined.wait(timeout=10)!=0
        triple=json.loads((root/'Failure103.json').read_text())
        assert triple['type']=='System.AggregateException',triple
        assert triple['inner_types']==['System.AggregateException','System.IO.IOException'],triple
        assert triple['flattened_types'].count('System.InvalidOperationException')==2,triple
        assert triple['flattened_types'].count('System.IO.IOException')==1,triple
        assert 'native fixture primary failure' in triple['flattened_messages'],triple
        assert 'owned fixture cleanup failure' in triple['flattened_messages'],triple
        assert not (root/'Cleanup103').exists()

        cleanup_log=(root/'CleanupFailure.log').open('wb')
        logs.append(cleanup_log)
        cleanup=DesktopProcess(command('Write',root,'-Producer','102','-Count','1','-CleanupFailure'),root,stdout=cleanup_log)
        peers.append(cleanup)
        assert cleanup.wait(timeout=10)!=0
        cleanup_failure=json.loads((root/'Failure102.json').read_text())
        assert cleanup_failure['type']=='System.AggregateException',cleanup_failure
        assert cleanup_failure['inner_types'][0]=='System.IO.IOException'
        assert (root/'Cleanup102').read_text()=='closed'
        assert 'owned fixture cleanup failure' in cleanup_failure['inner_messages'][1]
        assert holder.poll() is None
        (root/'Release').write_text('release')
        assert holder.wait(timeout=10)==0
        assert target.read_bytes()==data
        partial=data+b'{"incomplete":'
        target.write_bytes(partial)
        partial_log=(root/'Partial.log').open('wb')
        logs.append(partial_log)
        incomplete=DesktopProcess(command('Write',root,'-Producer','101','-Count','1'),root,stdout=partial_log)
        peers.append(incomplete)
        assert incomplete.wait(timeout=10)!=0
        failure_partial=json.loads((root/'Failure101.json').read_text())
        assert failure_partial['type']=='System.IO.IOException'
        assert 'incomplete trailing record' in failure_partial['message']
        assert target.read_bytes()==partial
        assert (root/'Cleanup101').read_text()=='closed'
        return {'writers':8,'records':640,'existing_record_preserved':True,'per_writer_order':True,'utf8_without_bom':True,'external_lock_failure':failure['type'],'primary_and_log_failure_preserved':True,'open_cleanup_and_log_failures_preserved':True,'incomplete_trailing_record_preserved_and_refused':True,'success_open_telemetry_failure_closes_owned_document':True,'telemetry_and_cleanup_failures_preserved':True,'all_owned_exits_confirmed':True,'native_cad_launched':False}
    finally:
        for process in peers:
            try:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=10)
            finally:
                process.close()
        for log in logs:
            log.close()


def main():
    began=monotonic()
    with TemporaryDirectory(prefix='OpenLogProof') as temporary:
        result=prove(Path(temporary))
        result['wall_seconds']=monotonic()-began
        print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
