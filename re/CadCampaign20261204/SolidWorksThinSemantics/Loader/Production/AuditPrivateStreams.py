import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import zipfile

P=argparse.ArgumentParser();P.add_argument('--reader-root',type=Path,required=True);P.add_argument('--evidence-root',type=Path,required=True);P.add_argument('--output',type=Path,required=True);A=P.parse_args();sys.path.insert(0,str(A.reader_root/'src'))
from convert.adapters.solidworks.Container.Container import SldprtArchive


def main():
 here=Path(__file__).resolve().parent;truth_path=here.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';raw=truth_path.read_bytes();expected=json.loads((here.parent/'Evidence/Closure.json').read_text())['native_truth_sha256']
 if sha256(raw).hexdigest()!=expected or A.output.exists():raise ValueError('Use original native truth and unused output')
 reports=[]
 for case in json.loads(raw)['cases']:
  if case['recipe']!='extrude-thin':continue
  path=A.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];bundle=path.read_bytes()
  if sha256(bundle).hexdigest()!=case['bundle_sha256']:raise ValueError('Original native bundle differs')
  with zipfile.ZipFile(path) as z:
   for f in case['archives']:
    data=z.read(f['file'])
    if sha256(data).hexdigest()!=f['sha256']:raise ValueError('Original native archive differs')
    archive=SldprtArchive.from_bytes(data);streams=[]
    for name in ('Contents/Config-0','Contents/Config-0-ResolvedFeatures','Contents/Config-0-ModelHeader','Contents/CMgr'):
     payload=archive.require(name);views=(payload.decode('latin1'),payload.decode('utf-16-le',errors='ignore'),payload[1:].decode('utf-16-le',errors='ignore'));patterns={'home_or_user_path':r'(?i)(?:[a-z]:[\\/](?:users|documents and settings)[\\/]|/(?:users|home)/)','any_absolute_drive_path':r'(?i)[a-z]:[\\/]','email_like':r'(?i)[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}','known_campaign_actor_token':r'(?i)\b(?:jdharcourt|jdharc|jdhar|odin|odinglynn|sshuser)\b'}
     flags={key:any(re.search(pattern,v) is not None for v in views) for key,pattern in patterns.items()};streams.append({'stream':name,'bytes':len(payload),'sha256':sha256(payload).hexdigest(),'sensitive_pattern_flags':flags,'ascii_printable_run_count':len(re.findall(rb'[\x20-\x7e]{4,}',payload)),'utf16_printable_run_count':len(re.findall(rb'(?:[\x20-\x7e]\x00){4,}',payload)),'unmodified':True})
    reports.append({'archive_sha256':f['sha256'],'configuration_sha256':case['configuration_sha256'],'streams':streams})
 counts={key:sum(v['sensitive_pattern_flags'][key] for item in reports for v in item['streams']) for key in reports[0]['streams'][0]['sensitive_pattern_flags']};out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'native_truth_sha256':expected,'archives':len(reports),'streams':sum(len(v['streams']) for v in reports),'flagged_stream_counts':counts,'sensitive_values_published':False,'stream_bytes_published':False,'fixture_publication_approved':False,'privacy_qualification':'not established by bounded string scanning; any detected marker prohibits proposed publication','results':reports};A.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'}))


if __name__=='__main__':main()
