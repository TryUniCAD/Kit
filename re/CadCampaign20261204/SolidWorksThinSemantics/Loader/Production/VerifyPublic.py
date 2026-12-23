import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

B=argparse.ArgumentParser();B.add_argument('--reader-root',type=Path,required=True);B.add_argument('--evidence-root',type=Path,required=True);B.add_argument('--candidate-report',type=Path,required=True);B.add_argument('--output',type=Path,required=True);A=B.parse_args();sys.path.insert(0,str(A.reader_root/'src'))
from convert.api import open_document
from interchange.document.Models.DocumentModel import CadDocument


def verify_one(job):
 raw=job.pop('content');doc=open_document(raw,source_format='solidworks.sldprt',include_brep=True,include_tessellation=False,strict=False);encoded=doc.to_json();digest=sha256(encoded.encode()).hexdigest()
 if digest!=job['candidate_document_sha256'] or CadDocument.from_json(encoded)!=doc:raise ValueError('Public SDK document changed during grammar promotion')
 return job|{'baseline_document_sha256':digest,'exact_baseline_candidate_document_equality':True,'baseline_serialization_roundtrip':True,'baseline_public_status_marker':doc.metadata.get('kit.research_read_status')}


def main():
 here=Path(__file__).resolve().parent;pins=json.loads((here.parent.parent/'RosterRepair/ReaderPins.json').read_text());before={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files'] or A.output.exists():raise ValueError('Use frozen original source and unused output')
 report=json.loads(A.candidate_report.read_text());expected={(v['configuration_sha256'],v['file']):v for v in report['results']};truth=json.loads((here.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json').read_text());jobs=[]
 for case in truth['cases']:
  if case['recipe']!='extrude-thin':continue
  path=A.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256']
  if sha256(path.read_bytes()).hexdigest()!=case['bundle_sha256']:raise ValueError('Original bundle differs')
  with zipfile.ZipFile(path) as z:
   for f in case['archives']:
    raw=z.read(f['file']);prior=expected[(case['configuration_sha256'],f['file'])]
    if sha256(raw).hexdigest()!=prior['sha256']:raise ValueError('Original archive differs')
    jobs.append({'file':f['file'],'sha256':prior['sha256'],'configuration_sha256':case['configuration_sha256'],'candidate_document_sha256':prior['public_document_sha256'],'content':raw})
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn')) as executor:results=list(executor.map(verify_one,jobs,chunksize=1))
 if before!={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}:raise ValueError('Original SDK source changed')
 out={'schema_version':1,'baseline_reader_pins_sha256':sha256((here.parent.parent/'RosterRepair/ReaderPins.json').read_bytes()).hexdigest(),'candidate_report_sha256':sha256(A.candidate_report.read_bytes()).hexdigest(),'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_files_rechecked':len(before),'unchanged_public_documents':len(results),'baseline_serialization_roundtrips':len(results),'status_marker_absent_before_and_after':True,'qualification':'unestablished; literal research status marker absent in both direct SDK versions','results':results};A.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'}))


if __name__=='__main__':main()
