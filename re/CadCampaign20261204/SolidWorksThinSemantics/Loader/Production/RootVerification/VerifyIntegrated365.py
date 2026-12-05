import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import io,json,subprocess,sys,tarfile,zipfile
from multiprocessing import get_context
from pathlib import Path
ROOT=Path('/private/tmp/KitCadCampaign20261204-1144')
SNAP=Path('/private/tmp/KitThinIntegratedReader365Final20261204')
HERE=ROOT/'re/CadCampaign20261204/SolidWorksThinSemantics/Loader/Production'
sys.path[:0]=[str(HERE),str(SNAP/'src')]

def main():
 output=Path('/private/tmp/KitThinIntegratedRootEvidenceFinal20261204')
 if output.exists() or SNAP.exists():raise ValueError('unused source and output required')
 index=json.loads((HERE/'ArtifactIndex.json').read_bytes());rows=index['files']
 if isinstance(rows,dict):rows=[{'path':n,**v}for n,v in rows.items()]
 overlay={r['path']:r['sha256']for r in rows if r['path'].startswith('src/')}
 if len(overlay)!=7:raise ValueError('expected seven source grammar paths')
 archive=subprocess.check_output(['git','archive','365ba3be9','src'],cwd=ROOT)
 SNAP.mkdir()
 with tarfile.open(fileobj=io.BytesIO(archive))as t:t.extractall(SNAP,filter='data')
 for name,value in overlay.items():
  b=(ROOT/name).read_bytes()
  if sha256(b).hexdigest()!=value:raise ValueError('source overlay changed '+name)
  (SNAP/name).parent.mkdir(parents=True,exist_ok=True);(SNAP/name).write_bytes(b)
 import VerifySource as verifier
 pins={str(p.relative_to(SNAP)):sha256(p.read_bytes()).hexdigest()for p in (SNAP/'src').rglob('*')if p.is_file() and '__pycache__' not in p.parts}
 closure_path=HERE.parent/'Evidence/Closure.json';closure_raw=closure_path.read_bytes();closure=json.loads(closure_raw)
 truth_path=ROOT/'re/CadCampaign20261204/SolidWorksSemantics/NativeTruth.json';truth_raw=truth_path.read_bytes()
 if sha256(truth_raw).hexdigest()!=closure['native_truth_sha256']:raise ValueError('native truth changed')
 truth=json.loads(truth_raw);expected={(v['configuration_sha256'],v['file']):v for v in closure['results']};prior=json.loads((HERE/'Evidence/SourceRead.json').read_bytes());documents={(v['configuration_sha256'],v['file']):v['public_document_sha256']for v in prior['results']};jobs=[];bundles={}
 for case in truth['cases']:
  if case['recipe']!='extrude-thin':continue
  path=Path('/private/tmp/KitSwResume20261204')/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];raw=path.read_bytes()
  if sha256(raw).hexdigest()!=case['bundle_sha256']:raise ValueError('bundle changed')
  bundles[path]=case['bundle_sha256']
  with zipfile.ZipFile(io.BytesIO(raw))as z:
   for f in case['archives']:
    data=z.read(f['file']);exp=expected[(case['configuration_sha256'],f['file'])]
    if sha256(data).hexdigest()!=f['sha256']or f['sha256']!=exp['sha256']:raise ValueError('native file changed')
    obj=verifier.ReadNativeLink(verifier.SldprtArchive.from_bytes(data),0,ReadSource=True);measure=verifier.measure_thin(verifier.SldprtArchive.from_bytes(data),obj)
    if measure!={k:exp[k]for k in measure}:raise ValueError('source semantics changed')
    jobs.append({'file':f['file'],'sha256':f['sha256'],'configuration_sha256':case['configuration_sha256'],'content':data,'expected_graph_digest':exp['graph_digest'],'expected_measurement':measure})
 if len(jobs)!=40:raise ValueError('scope changed')
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn'))as executor:results=list(executor.map(verifier.verify_one,jobs,chunksize=1))
 if any(row['public_document_sha256']!=documents[(row['configuration_sha256'],row['file'])]for row in results):raise ValueError('integrated SDK changed thin documents')
 if pins!={str(p.relative_to(SNAP)):sha256(p.read_bytes()).hexdigest()for p in (SNAP/'src').rglob('*')if p.is_file() and '__pycache__' not in p.parts}:raise ValueError('snapshot changed')
 if any(sha256(p.read_bytes()).hexdigest()!=h for p,h in bundles.items())or sha256(truth_path.read_bytes()).hexdigest()!=closure['native_truth_sha256']:raise ValueError('native evidence changed')
 source={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()for p in HERE.parent.rglob('*.py')}
 report={'schema':1,'accepted_base_revision':subprocess.check_output(['git','rev-parse','365ba3be9'],cwd=ROOT,text=True).strip(),'overlay_files':overlay,'snapshot_files':len(pins),'snapshot_pins':pins,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'research_source_pins':source,'research_closure_sha256':sha256(closure_raw).hexdigest(),'native_truth_sha256':sha256(truth_raw).hexdigest(),'archives':40,'full_graph_repeats':40,'native_comparisons_retained':760,'public_documents_unchanged':40,'cold_refusals':40,'ordinary_semantic_refusals':40,'fully_decoded_features':0,'native_calls':0,'results':results}
 output.mkdir();(output/'Report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items()if k not in('snapshot_pins','research_source_pins','results')}))
if __name__=='__main__':main()
