# SPDX-License-Identifier: MIT
import argparse
import hashlib
import json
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
    parser.add_argument('--offline-workers',type=int,default=18)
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
    command=[sys.executable,'-B',str(root/'re/automation/InferenceGrid/RunFeatureCatalogue.py'),
        '--directory',str(directory/'Catalogue'),'--solidworks-catalogue',inputs['catalogue']['path'],
        '--author-samples','--capture-mode','discovery','--authoring-cases',inputs['cases']['path'],
        '--solidworks-host',inputs['host']['path'],'--native-ready','--workers',str(args.offline_workers),
        '--reserved-memory-mib','2048','--max-seconds',str(args.seconds)]
    revision=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    from EncoderRoundTrip.DesktopCapacity import DesktopCapacity
    record={'source_revision':revision,'started':started,'inputs':inputs,'command':command,'status':'failed'}
    try:
        with DesktopCapacity(resource,32) as monitor:
            with (directory/'Catalogue.log').open('xb') as log:
                before=time.monotonic()
                completed=subprocess.run(command,cwd=root,stdout=log,stderr=subprocess.STDOUT,check=False,
                    creationflags=subprocess.CREATE_NO_WINDOW)
                record.update(returncode=completed.returncode,child_wall_seconds=time.monotonic()-before)
                monitor.sample()
        lines=[]
        for line in (resource/'DesktopUtilization.jsonl').read_text().splitlines():
            value=json.loads(line)
            value['host_cpu_percent']=None if value['host_busy_cores'] is None else value['host_busy_cores']/monitor.logical_cpus*100
            value['physical_memory_used_percent']=(1-value['available_physical_bytes']/value['total_physical_bytes'])*100
            value['commit_used_percent']=(1-value['available_commit_bytes']/value['commit_limit_bytes'])*100
            lines.append(value)
        (directory/'WholeTimeline.jsonl').write_text(''.join(json.dumps(value,separators=(',',':'))+'\n' for value in lines))
        result=directory/'Catalogue/CatalogueResult.json'
        if result.exists():
            record.update(catalogue_result_sha256=hashlib.sha256(result.read_bytes()).hexdigest(),catalogue_result=json.loads(result.read_bytes()))
        record.update(status='measured',resource_summary=monitor.summary)
    finally:
        record.update(ended=time.time(),wall_seconds=time.monotonic()-began)
        WriteJson(directory/'WholeCommand.json',record)
    print(json.dumps({key:record[key] for key in ('status','returncode','child_wall_seconds','wall_seconds')},sort_keys=True))
    return record['returncode']


if __name__=='__main__':
    raise SystemExit(main())
