import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import zipfile

P=argparse.ArgumentParser();P.add_argument('--reader-root',type=Path,required=True);P.add_argument('--evidence-root',type=Path,required=True);P.add_argument('--audit',type=Path,required=True);P.add_argument('--output',type=Path,required=True);A=P.parse_args();sys.path.insert(0,str(A.reader_root/'src'))
from convert.adapters.solidworks.Container.Container import SldprtArchive


def main():
 here=Path(__file__).resolve().parent;truth_path=here.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';raw=truth_path.read_bytes();audit=json.loads(A.audit.read_text())
 if sha256(raw).hexdigest()!=audit['native_truth_sha256'] or A.output.exists():raise ValueError('Use original native truth and unused output')
 audit_by_sha={v['archive_sha256']:v for v in audit['results']};results=[];counts=Counter();eligible=[]
 for case in json.loads(raw)['cases']:
  if case['recipe']!='extrude-thin':continue
  path=A.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256']
  if sha256(path.read_bytes()).hexdigest()!=case['bundle_sha256']:raise ValueError('Original bundle differs')
  with zipfile.ZipFile(path) as z:
   for f in case['archives']:
    data=z.read(f['file'])
    if sha256(data).hexdigest()!=f['sha256']:raise ValueError('Original archive differs')
    archive=SldprtArchive.from_bytes(data);roster=[];blocked=False
    for s in audit_by_sha[f['sha256']]['streams']:
     payload=archive.require(s['stream'])
     if sha256(payload).hexdigest()!=s['sha256']:raise ValueError('Original stream differs')
     matches=set()
     for view in (payload.decode('latin1'),payload.decode('utf-16-le',errors='ignore'),payload[1:].decode('utf-16-le',errors='ignore')):matches.update(v.group().rstrip() for v in re.finditer(r'(?i)[a-z]:[\\/][\x20-\x7e]*',view))
     category=Counter()
     for value in matches:
      norm=value.lower().replace('/','\\')
      if re.match(r'^[a-z]:\\(?:users|documents and settings)\\',norm):name='user_home'
      elif re.match(r'^[a-z]:\\programdata\\solidworks\\solidworks 20\d\d\\templates\\(?:part|assembly|drawing)\.(?:prtdot|asmdot|drwdot)$',norm):name='public_vendor_programdata_template'
      elif re.match(r'^[a-z]:\\program files(?: \(x86\))?\\(?:solidworks corp|common files\\solidworks shared)\\[^\x00]*\.(?:dll|exe|prtdot|asmdot|drwdot)$',norm):name='public_vendor_install'
      elif re.search(r'(?i)(?:kit|campaign|research|temp|tmp)',norm):name='research_or_private_document'
      else:name='unclassified'
      category[name]+=1
     sensitive=any(v for k,v in s['sensitive_pattern_flags'].items() if k!='any_absolute_drive_path');private=any(category[k] for k in ('user_home','research_or_private_document','unclassified'));blocked=blocked or sensitive or private
     if s['sensitive_pattern_flags']['any_absolute_drive_path'] and not matches:blocked=True;category['unclassified']+=1
     counts.update(category);roster.append({'stream':s['stream'],'sha256':s['sha256'],'category_counts':dict(category),'other_sensitive_marker':sensitive,'eligible_by_bounded_path_classification':not sensitive and not private})
    if not blocked:eligible.append(f['sha256'])
    results.append({'archive_sha256':f['sha256'],'streams':roster,'all_required_streams_pass_bounded_path_classification':not blocked})
 out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'audit_sha256':sha256(A.audit.read_bytes()).hexdigest(),'native_truth_sha256':audit['native_truth_sha256'],'archives':len(results),'category_counts':dict(counts),'eligible_case_hashes':eligible,'fixture_publication_approved':False,'privacy_qualification':'bounded path classification only; no sensitive values or bytes emitted','results':results};A.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'}))


if __name__=='__main__':main()
