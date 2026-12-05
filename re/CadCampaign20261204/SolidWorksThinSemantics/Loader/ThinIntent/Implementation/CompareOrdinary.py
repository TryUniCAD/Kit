import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

P=argparse.ArgumentParser();P.add_argument('--reader-root',type=Path,required=True);P.add_argument('--evidence-root',type=Path,required=True);P.add_argument('--pins',type=Path,required=True);P.add_argument('--output',type=Path,required=True);P.add_argument('--reference',type=Path);A=P.parse_args();sys.path.insert(0,str(A.reader_root/'src'))
from convert.api import open_document


def inspect(job):
 raw=job.pop('content');outcomes=[]
 for include in (True,False):
  try:
   doc=open_document(raw,source_format='solidworks.sldprt',include_brep=include,include_tessellation=False,strict=False);outcomes.append({'include_brep':include,'outcome':'document','document_sha256':sha256(doc.to_json().encode()).hexdigest()})
  except (ValueError,TypeError,KeyError,IndexError) as e:outcomes.append({'include_brep':include,'outcome':'refused','error_type':type(e).__name__,'error_text_sha256':sha256(str(e).encode()).hexdigest()})
 return job|{'outcomes':outcomes}


def main():
 if A.output.exists():raise ValueError('Use unused output')
 pins=json.loads(A.pins.read_text());before={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files']:raise ValueError('Pinned source differs')
 here=Path(__file__).resolve().parent;path=here.parent.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';raw=path.read_bytes();expected='237fbc4e1e10b0912c81e8546eb4a8f438efa61c0d1af1e18542fcdd21049bde'
 if sha256(raw).hexdigest()!=expected:raise ValueError('Native truth differs')
 jobs=[];bundles={}
 for c in json.loads(raw)['cases']:
  if c['recipe']=='extrude-thin':continue
  path=A.evidence_root/('Batch'+str(c['batch'])+'Bundles')/c['bundle_sha256'];bundles[path]=c['bundle_sha256']
  if sha256(path.read_bytes()).hexdigest()!=c['bundle_sha256']:raise ValueError('Original bundle differs')
  with zipfile.ZipFile(path) as z:
   for f in c['archives']:
    data=z.read(f['file'])
    if sha256(data).hexdigest()!=f['sha256']:raise ValueError('Original archive differs')
    jobs.append({'file':f['file'],'sha256':f['sha256'],'configuration_sha256':c['configuration_sha256'],'content':data})
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn')) as executor:results=list(executor.map(inspect,jobs,chunksize=1))
 if before!={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']} or any(sha256(p.read_bytes()).hexdigest()!=h for p,h in bundles.items()):raise ValueError('Source or native bundle changed')
 if A.reference is not None:
  if json.loads(A.reference.read_text())['results']!=results:raise ValueError('Ordinary SDK documents or refusals changed')
 outcomes=[o for v in results for o in v['outcomes']];out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins_sha256':sha256(A.pins.read_bytes()).hexdigest(),'native_truth_sha256':expected,'archives':len(results),'document_outcomes':sum(v['outcome']=='document' for v in outcomes),'refusal_outcomes':sum(v['outcome']=='refused' for v in outcomes),'reference_sha256':sha256(A.reference.read_bytes()).hexdigest() if A.reference else None,'exact_outcome_and_document_json_equality':True if A.reference else None,'results':results};A.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'}))


if __name__=='__main__':main()
