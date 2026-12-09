# SPDX-License-Identifier: MIT
import argparse
import hashlib
import json
import os
import signal
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'re/automation')]

from NativeAcceptance.Records import WriteJson


def main():
    began=time.monotonic()
    started=time.time()
    parser=argparse.ArgumentParser(description='Measure a complete matched catalogue command and host resource timeline',allow_abbrev=False)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--cases',type=Path,required=True)
    parser.add_argument('--host',type=Path,required=True)
    parser.add_argument('--seconds',type=int,default=1800)
    parser.add_argument('--offline-workers',type=int,default=64,help='offline worker ceiling (default: maximum 64, subject to resource admission)')
    args=parser.parse_args()
    root=args.root.resolve(strict=True)
    directory=args.directory.resolve()
    if root!=ROOT or directory.is_relative_to(root) or directory.exists():
        raise ValueError('use this source root and a fresh output directory outside it')
    if not 1<=args.seconds<=86400 or not 1<=args.offline_workers<=64:
        raise ValueError('invalid catalogue time or offline worker bound')
    inputs={}
    for key,path in [('cases',args.cases),('host',args.host),('catalogue',root/'re/solidworks/PlannerCatalog/Sources/FeaturePlan.json')]:
        path=path.resolve(strict=True)
        inputs[key]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    directory.mkdir()
    resource=directory/'WholeResources'
    resource.mkdir()
    command=[sys.executable,'-B','-m','KitCli','run','--root',str(root),'solidworks',
        '--directory',str(directory/'Programme'),'--chunk-seconds',str(min(args.seconds,3600)),
        '--chunk-cases',str(min(60,len(json.loads(args.cases.read_bytes())['cases']))),'--catalogue',inputs['catalogue']['path'],
        '--author-samples','--capture-mode','discovery','--authoring-grid','baseline','--authoring-cases',inputs['cases']['path'],
        '--solidworks-host',inputs['host']['path'],'--native-ready','--workers',str(args.offline_workers),
        '--reserved-memory-mib','2048']
    revision=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    from EncoderRoundTrip.DesktopCapacity import DesktopCapacity
    record={'source_revision':revision,'started':started,'inputs':inputs,'command':command,'status':'failed'}
    try:
        with DesktopCapacity(resource,32) as monitor:
            with (directory/'Catalogue.log').open('xb') as log:
                before=time.monotonic()
                from WindowsProcess import WindowsProcess
                environment=dict(os.environ)
                environment['PYTHONPATH']=os.pathsep.join(str(root/path) for path in ('Cli','src','re/automation'))
                child=WindowsProcess(command,root,environment,log.fileno(),log.fileno())
                try:
                    record['returncode']=child.wait()
                finally:
                    try:
                        if child.poll() is None:
                            record['graceful_stop_requested']=child.signal(signal.SIGTERM)
                            try:
                                child.wait(timeout=45)
                            except subprocess.TimeoutExpired:
                                record['forced_owned_command_stop']=child.signal(9)
                                child.wait(timeout=15)
                        record['command_exit_proof']=child.finish()
                        record['owned_command_exit_observed']=child.poll() is not None
                        record['child_wall_seconds']=time.monotonic()-before
                    finally:
                        child.close()
                monitor.sample()
        lines=[]
        for line in (resource/'DesktopUtilization.jsonl').read_text().splitlines():
            value=json.loads(line)
            value['host_cpu_percent']=None if value['host_busy_cores'] is None else value['host_busy_cores']/monitor.logical_cpus*100
            value['physical_memory_used_percent']=(1-value['available_physical_bytes']/value['total_physical_bytes'])*100
            value['commit_used_percent']=(1-value['available_commit_bytes']/value['commit_limit_bytes'])*100
            lines.append(value)
        (directory/'WholeTimeline.jsonl').write_text(''.join(json.dumps(value,separators=(',',':'))+'\n' for value in lines))
        for name,path in [('programme',directory/'Programme/ProgrammeCatalogueResult.json'),
                          ('catalogue',directory/'Programme/Catalogue/CatalogueResult.json')]:
            if path.exists():
                record[name+'_result_path']=str(path)
                record[name+'_result_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
                record[name+'_result']=json.loads(path.read_bytes())
        record['chunk_receipts']=[{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'receipt':json.loads(path.read_bytes())}
            for path in sorted((directory/'Programme').glob('CatalogueChunk*Receipt.json'))]
        record.update(status='measured',resource_summary=monitor.summary)
    finally:
        record.update(ended=time.time(),wall_seconds=time.monotonic()-began)
        WriteJson(directory/'WholeCommand.json',record)
    print(json.dumps({key:record[key] for key in ('status','returncode','child_wall_seconds','wall_seconds')},sort_keys=True))
    return record['returncode']


if __name__=='__main__':
    raise SystemExit(main())
