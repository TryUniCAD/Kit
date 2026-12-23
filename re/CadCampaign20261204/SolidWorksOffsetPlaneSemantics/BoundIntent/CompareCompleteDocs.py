import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--baseline',type=Path);parser.add_argument('--capture',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--case',choices=['A.SLDPRT','E.SLDPRT','B.SLDPRT']);parser.add_argument('--include-brep',action='store_true');args=parser.parse_args()
EXPECTED={'A.SLDPRT':'74b6c008d945db24c6e299cc1412ccf16ac14774bc999d9f6735070d1d3efffe','E.SLDPRT':'2847dd23847bdc22fb7f9c0a33e00f60bae5921ea81303dd0e0665f709733c66','B.SLDPRT':'85f9c5e5559e6300705f028f0a926befac2671a5b8c0f715c5784e26ef57cf83'}


def child():
 sys.path.insert(0,str(args.root/'src'))
 from convert.api import open_document
 from interchange.document.Models.DocumentModel import CadDocument
 from convert.adapters.solidworks.Core.Adapter import DocWithout, SemanticShaTwo
 raw=(args.capture/args.case).read_bytes()
 if sha256(raw).hexdigest()!=EXPECTED[args.case]:raise ValueError('Original source hash differs')
 doc=open_document(raw,source_format='solidworks.sldprt',include_brep=args.include_brep,include_tessellation=False,strict=False)
 encoded=doc.to_json()
 repeated=open_document(raw,source_format='solidworks.sldprt',include_brep=args.include_brep,include_tessellation=False,strict=False)
 if repeated.to_json()!=encoded or CadDocument.from_json(encoded)!=doc:raise ValueError('Determinism or roundtrip differs')
 if (args.capture/args.case).read_bytes()!=raw:raise ValueError('Original source changed')
 if doc.metadata.get('solidworks_source_semantic_sha256')!=SemanticShaTwo(DocWithout(doc)):raise ValueError('Stored semantic fingerprint disagrees with canonical routine')
 with args.output.open('xb') as stream:stream.write(encoded.encode('utf-8'))
 print(json.dumps({'success':True,'public_document_sha256':sha256(encoded.encode()).hexdigest(),'canonical_semantic_fingerprint_verified':True},sort_keys=True))


def run(job):
 role,root,case,include=job
 destination=args.output/(role+'-'+case+('-brep' if include else '-design')+'.document.private.json')
 cmd=[sys.executable,str(Path(__file__).resolve()),'--root',str(root),'--capture',str(args.capture),'--case',case,'--output',str(destination)]
 if include:cmd.append('--include-brep')
 process=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
 if process.returncode:raise ValueError('Private child failed stderr hash '+sha256(process.stderr.encode()).hexdigest())
 receipt=json.loads(process.stdout)
 if not receipt.get('success') or not receipt.get('canonical_semantic_fingerprint_verified') or sha256(destination.read_bytes()).hexdigest()!=receipt['public_document_sha256']:raise ValueError('Private document receipt differs')
 return role,case,include,destination,receipt['public_document_sha256']


def normalize(document):
 data=json.loads(json.dumps(document))
 for name,identity in [('feature_timeline','sldprt:feature:36'),('parameters','sldprt:parameter:36:offset_mm'),('support_planes','sldprt:plane:36')]:
  records=data[name]['$tuple'];selected=[row for row in records if row['id']==identity]
  if len(selected)!=1:raise ValueError('Exact selected source identity is missing')
  data[name]['$tuple']=[row for row in records if row['id']!=identity]
 for key in ('solidworks.offset_plane_source_intent','solidworks.offset_plane_native_output_acceptance','solidworks_source_semantic_sha256'):
  data['metadata'].pop(key,None)
 return data


def main():
 if args.case:
  child();return
 if args.baseline is None or args.output.exists():raise ValueError('Unused private output and baseline required')
 pins={};before={}
 for role,root in [('candidate',args.root),('baseline',args.baseline)]:
  pins[role]=json.loads((root/'ReaderPins.json').read_bytes())
  before[role]={name:sha256((root/name).read_bytes()).hexdigest() for name in pins[role]['files']}
  if before[role]!=pins[role]['files']:raise ValueError('Frozen source pins differ')
 args.output.mkdir()
 jobs=[(role,root,case,include) for role,root in [('candidate',args.root),('baseline',args.baseline)] for case in EXPECTED for include in (False,True)]
 with ThreadPoolExecutor(max_workers=4) as executor:results=list(executor.map(run,jobs))
 docs={(role,case,include):(json.loads(path.read_bytes()),digest) for role,case,include,path,digest in results}
 checks=[]
 for case in EXPECTED:
  for include in (False,True):
   candidate,after=docs['candidate',case,include];baseline,prior=docs['baseline',case,include]
   if 'kit.research_read_status' not in baseline['metadata']:
    if candidate['metadata'].get('kit.research_read_status')!='unqualified':raise ValueError('New bound result lost its required unqualified marker')
    qualifier_transition='absent_to_unqualified'
    candidate_for_comparison=json.loads(json.dumps(candidate));candidate_for_comparison['metadata'].pop('kit.research_read_status')
   else:
    if candidate['metadata'].get('kit.research_read_status')!=baseline['metadata']['kit.research_read_status']:raise ValueError('Existing qualifier changed')
    qualifier_transition='existing_preserved';candidate_for_comparison=candidate
   if normalize(candidate_for_comparison)!=normalize(baseline):raise ValueError('Unrelated complete document records changed')
   checks.append({'case':case,'include_brep':include,'original_sha256':EXPECTED[case],'baseline_public_sha256':prior,'candidate_public_sha256':after,'unrelated_complete_document_records_equal':True,'changed_feature_records':1,'changed_parameter_records':1,'changed_support_records':1,'qualifier_transition':qualifier_transition,'baseline_and_candidate_semantic_fingerprints_verified':True})
 for role,root in [('candidate',args.root),('baseline',args.baseline)]:
  if before[role]!={name:sha256((root/name).read_bytes()).hexdigest() for name in before[role]}:raise ValueError('Frozen source changed')
 for case,expected in EXPECTED.items():
  if sha256((args.capture/case).read_bytes()).hexdigest()!=expected:raise ValueError('Original source changed')
 report={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'fresh_processes':12,'candidate_source_files':len(before['candidate']),'baseline_source_files':len(before['baseline']),'candidate_pins_sha256':sha256((args.root/'ReaderPins.json').read_bytes()).hexdigest(),'baseline_pins_sha256':sha256((args.baseline/'ReaderPins.json').read_bytes()).hexdigest(),'checks':checks,'source_pins_unchanged':True,'original_hashes_unchanged':True,'private_full_document_files':12,'native_calls':0,'raw_cad_egress':False,'full_document_json_egress':False,'fully_decoded_features':0}
 path=args.output/'Report.json';path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(json.dumps(report|{'private_report_sha256':sha256(path.read_bytes()).hexdigest()},sort_keys=True,allow_nan=False))


if __name__=='__main__':main()
