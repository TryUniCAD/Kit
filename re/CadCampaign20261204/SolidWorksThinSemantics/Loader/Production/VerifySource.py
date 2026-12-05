import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

BOOT=argparse.ArgumentParser(add_help=False);BOOT.add_argument('--reader-root',type=Path,required=True);ARGS,_=BOOT.parse_known_args();ROOT=ARGS.reader_root;HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(ROOT/'src'),str(HERE.parent)]
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.api import open_document
from interchange.document.Models.DocumentModel import CadDocument
from ThinClosureMetrics import graph_digest,measure_thin


def verify_one(job):
 raw=job.pop('content');archive=SldprtArchive.from_bytes(raw);first=ReadNativeLink(archive,0,ReadSource=True);second=ReadNativeLink(archive,0,ReadSource=True);digest=graph_digest(first)
 if digest!=graph_digest(second) or digest!=job['expected_graph_digest']:raise ValueError('Production complete source graph differs')
 actual=measure_thin(archive,first)
 if actual!=job['expected_measurement']:raise ValueError('Production source semantics differ')
 report=first.ResolvedValue.ReportValue
 if not report['completed'] or report['missing_schemas'] or report['provisional_schemas']:raise ValueError('Incomplete production source graph')
 nodes=IndexFeatures(first);thin=nodes[actual['native_feature_id']]
 try:ReadExtrude(first,thin,nodes)
 except ValueError as e:
  if 'moExtrusion_c' not in str(e):raise
 else:raise ValueError('Thin source was promoted to ordinary extrusion')
 try:ReadNativeLink(archive,0,ReadSource=False)
 except ValueError as e:cold_refusal=str(e)
 else:raise ValueError('Cold context admitted native thin source')
 model=NativePartModel(archive,None)
 if model.saved_blind_body is not None or any(v.TypedLines is not None for v in model.sketches):raise ValueError('Grammar alone promoted thin profile/body semantics')
 doc=open_document(raw,source_format='solidworks.sldprt',include_brep=True,include_tessellation=False,strict=False);encoded=doc.to_json()
 if CadDocument.from_json(encoded)!=doc:raise ValueError('Public SDK document serialization differs')
 if any(v.design_body_id for v in doc.brep.bodies) if doc.brep is not None else True:raise ValueError('Thin body was semantically bound or omitted')
 return {k:v for k,v in job.items() if not k.startswith('expected_')}|{'graph_digest':digest,'source_graph_repeated':True,'exact_frozen_research_graph':True,'actual_source_owners_and_intent_geometry_unchanged':True,'complete_report':True,'cold_refused':True,'cold_refusal':cold_refusal,'ordinary_extrusion_refused':True,'public_body_semantic_binding':False,'public_document_roundtrip':True,'public_research_status_marker':doc.metadata.get('kit.research_read_status'),'public_document_sha256':sha256(encoded.encode()).hexdigest(),'root_count':len(first.ResolvedValue.RootsValue),'map_counter':first.ResolvedValue.MapValue.CounterValue,'fully_decoded_feature':False}


def main():
 p=argparse.ArgumentParser(parents=[BOOT]);p.add_argument('--evidence-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 if args.output.exists():raise ValueError('Use unused output')
 pins=json.loads((HERE/'ReaderPins.json').read_text());source={str(p.relative_to(HERE)):sha256(p.read_bytes()).hexdigest() for p in HERE.rglob('*.py')}
 for n,h in pins['files'].items():
  if sha256((ROOT/n).read_bytes()).hexdigest()!=h:raise ValueError('Pinned source differs: '+n)
 closure=json.loads((HERE.parent/'Evidence/Closure.json').read_text());expected={(v['configuration_sha256'],v['file']):v for v in closure['results']};truth_path=HERE.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';truth_raw=truth_path.read_bytes();truth=json.loads(truth_raw);jobs=[];bundle_pins={}
 if sha256(truth_raw).hexdigest()!=closure['native_truth_sha256']:raise ValueError('Independent native truth changed')
 for case in truth['cases']:
  if case['recipe']!='extrude-thin':continue
  path=args.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];data=path.read_bytes()
  if sha256(data).hexdigest()!=case['bundle_sha256']:raise ValueError('Native bundle differs')
  bundle_pins[path]=case['bundle_sha256']
  with zipfile.ZipFile(path) as z:
   for f in case['archives']:
    raw=z.read(f['file'])
    if sha256(raw).hexdigest()!=f['sha256']:raise ValueError('Native archive differs')
    exp=expected[(case['configuration_sha256'],f['file'])]
    if f['sha256']!=exp['sha256'] or case['bundle_sha256']!=exp['bundle_sha256']:raise ValueError('Original native identity differs from sealed closure')
    link=ReadNativeLink(SldprtArchive.from_bytes(raw),0,ReadSource=True);measurement=measure_thin(SldprtArchive.from_bytes(raw),link)
    keys=measurement.keys()
    if measurement!={k:exp[k] for k in keys}:raise ValueError('Native source proof differs from sealed closure')
    jobs.append({'file':f['file'],'sha256':f['sha256'],'configuration_sha256':case['configuration_sha256'],'content':raw,'expected_graph_digest':exp['graph_digest'],'expected_measurement':measurement})
 if len(jobs)!=40:raise ValueError('Source grammar scope differs')
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn')) as executor:results=list(executor.map(verify_one,jobs,chunksize=1))
 for n,h in pins['files'].items():
  if sha256((ROOT/n).read_bytes()).hexdigest()!=h:raise ValueError('Pinned source changed: '+n)
 for path,h in bundle_pins.items():
  if sha256(path.read_bytes()).hexdigest()!=h:raise ValueError('Original native bundle changed')
 if sha256(truth_path.read_bytes()).hexdigest()!=closure['native_truth_sha256']:raise ValueError('Independent native truth changed')
 if source!={str(p.relative_to(HERE)):sha256(p.read_bytes()).hexdigest() for p in HERE.rglob('*.py')}:raise ValueError('Process source changed')
 report={'schema_version':1,'accepted_base_revision':pins['accepted_base_revision'],'overlay_files':pins['overlay_files'],'source_pins_sha256':sha256((HERE/'ReaderPins.json').read_bytes()).hexdigest(),'process_source_pins':source,'research_closure_sha256':sha256((HERE.parent/'Evidence/Closure.json').read_bytes()).hexdigest(),'native_truth_sha256':closure['native_truth_sha256'],'original_bundle_hashes_rechecked_after':len(bundle_pins),'archives':len(results),'production_graphs_match_frozen_research':len(results),'native_correlations_retained':closure['native_semantic_and_intent_geometry_agreements'],'cold_refusals':len(results),'ordinary_semantic_refusals':len(results),'serialization_roundtrips':len(results),'production_thin_qualification':False,'fully_decoded_features':0,'native_calls':0,'results':results};args.output.mkdir();(args.output/'Report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='results'}))


if __name__=='__main__':main()
