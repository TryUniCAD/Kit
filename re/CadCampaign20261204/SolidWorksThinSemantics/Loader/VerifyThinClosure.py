import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from math import isclose
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

BOOT=argparse.ArgumentParser(add_help=False);BOOT.add_argument('--reader-root',type=Path,required=True);ARGS,_=BOOT.parse_known_args();ROOT=ARGS.reader_root;HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'re/automation')]
from convert.adapters.solidworks.Container.Container import SldprtArchive
from ReadThinGraph import ReadThinGraph
from ThinClosureMetrics import measure_thin,graph_digest


def same(a,b):
 if type(a) in (float,int) and type(b) in (float,int):return isclose(a,b,rel_tol=1e-9,abs_tol=1e-6)
 if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b,strict=True))
 return a==b


def verify_one(job):
 archive=SldprtArchive.from_bytes(job['content']);link=ReadThinGraph(archive);digest=graph_digest(link);repeat=ReadThinGraph(archive)
 if digest!=graph_digest(repeat):raise ValueError('Complete thin graph is nondeterministic')
 try:actual=measure_thin(archive,link)
 except Exception as e:raise ValueError(job['file']+' '+job['configuration_sha256']+': '+str(e)) from e
 native=job['native'];feature=next(v for v in native['feature_tree'] if v['name']=='RecipeFeature');operation=feature['operation'];profile=next(v for v in native['sketches'] if v['name']==actual['profile_name'])
 if feature['suppressed'] or feature['type']!='ExtruThin' or not profile['fully_defined']:raise ValueError('Native thin feature or profile state differs')
 pairs=[('thin',operation['thin'],actual['feature']['class']=='moExtruThin_c'),('depth1_m',operation['depth1_m'],actual['depth']['metres']),('thickness1_m',operation['thickness1_m'],actual['first_thickness']['metres']),('thickness2_live_parameter_m',operation['thickness2_m'],actual['second_thickness']['metres']),('thin_type',operation['thin_type'],actual['thin_mode']),('reverse_direction',operation['reverse_direction'],actual['native_reverse']),('single_end',not operation['both_directions'],bool(actual['single_end'])),('end_conditions',[operation['end1'],operation['end2']],actual['end_conditions']),('from_type',operation['from_type'],actual['start_type']),('profile_dependency',actual['profile_name'] in feature['parents'],True),('profile_length_mm',profile['entities'][0]['length_mm'],actual['profile_length_mm']),('native_constraint_types',sorted(v['type'] for v in profile['relations']),sorted(actual['profile_constraint_proof']['native_constraint_type_roster'])),('normal_world',profile['normal_world'],actual['support_frame']['z_axis']),('body_count',native['body_count'],1),('surface_body_count',native['surface_body_count'],0)]
 for name in ('volume_mm3','center_of_mass_mm','bounds_mm'):pairs.append(('intent_'+name,native[name],actual['derived_geometry'][name]))
 pairs.append(('integrated_volume_mm3',native['volume_mm3'],actual['derived_geometry']['integrated_volume_mm3']))
 checks=[{'subject':n,'native':a,'reader':b,'agreement':same(a,b)} for n,a,b in pairs]
 if not all(v['agreement'] for v in checks):raise ValueError('Native/typed semantic mismatch: '+json.dumps([v for v in checks if not v['agreement']]))
 report=link.ResolvedValue.ReportValue
 if not report['completed'] or report['missing_schemas'] or report['provisional_schemas']:raise ValueError('Graph is incomplete')
 return {k:v for k,v in job.items() if k not in ('content','native')}|actual|{'checks':checks,'graph_digest':digest,'graph_repeated_deterministically':True,'resolved_stream_bytes':len(archive.require(link.StreamName)),'resolved_root_count':len(link.ResolvedValue.RootsValue),'final_map_counter':link.ResolvedValue.MapValue.CounterValue,'schema_count':len(report['used_schemas']),'native_byte_fields':report['native_byte_fields'],'research_schema_extension':True,'production_qualification':False,'secondary_parameter_vs_api':{'parameter_m':actual['second_thickness']['metres'],'display_cache_m':actual['second_thickness']['cached_metres'],'api_reverse_thickness_m':operation['thickness2_m'],'live_parameter_agrees_native_api':same(actual['second_thickness']['metres'],operation['thickness2_m']),'control_activity_qualification':'not independently edited; unresolved','raw_values_agree':same(actual['second_thickness']['metres'],operation['thickness2_m'])}}


def main():
 p=argparse.ArgumentParser(parents=[BOOT]);p.add_argument('--evidence-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--workers',type=int,default=4);args=p.parse_args()
 if args.output.exists() or not 1<=args.workers<=4:raise ValueError('Use unused output and bounded workers')
 pins_path=HERE.parent/'RosterRepair/ReaderPins.json';pins=json.loads(pins_path.read_text())
 for n,h in pins['files'].items():
  if sha256((ROOT/n).read_bytes()).hexdigest()!=h:raise ValueError('Frozen source differs: '+n)
 local={p.name:sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')}
 truth_path=HERE.parent.parent/'SolidWorksSemantics/NativeTruth.json';raw=truth_path.read_bytes();scope=json.loads((HERE.parent/'InputScope.json').read_text())
 if sha256(raw).hexdigest()!=scope['native_truth_sha256']:raise ValueError('Independent native truth differs')
 jobs=[]
 for case in json.loads(raw)['cases']:
  if case['recipe']!='extrude-thin':continue
  before,after=(case['controls'][k] for k in ('healthy_control_before','healthy_control_after'))
  if before['native_sha256']!=after['native_sha256'] or before['body_count']<=0 or not same(before['volume_mm3'],after['volume_mm3']) or not same(before['center_of_mass_mm'],after['center_of_mass_mm']):raise ValueError('Healthy native controls differ')
  path=args.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];content=path.read_bytes()
  if sha256(content).hexdigest()!=case['bundle_sha256']:raise ValueError('Native bundle differs')
  with zipfile.ZipFile(path) as z:
   if set(z.namelist())!={v['file'] for v in case['archives']}:raise ValueError('Native roster differs')
   for f in case['archives']:
    data=z.read(f['file'])
    if sha256(data).hexdigest()!=f['sha256'] or len(data)!=f['size_bytes']:raise ValueError('Native archive differs')
    jobs.append({'file':f['file'],'sha256':f['sha256'],'configuration_sha256':case['configuration_sha256'],'bundle_sha256':case['bundle_sha256'],'content':data,'native':case['native'][f['file']]})
 if len(jobs)!=40:raise ValueError('Thin scope differs')
 with ProcessPoolExecutor(max_workers=args.workers,mp_context=get_context('spawn')) as executor:results=list(executor.map(verify_one,jobs,chunksize=1))
 for n,h in pins['files'].items():
  if sha256((ROOT/n).read_bytes()).hexdigest()!=h:raise ValueError('Frozen source changed: '+n)
 if local!={p.name:sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')}:raise ValueError('Research grammar changed')
 report={'schema_version':1,'accepted_base_revision':pins['accepted_base_revision'],'overlay_files':pins['overlay_files'],'reader_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'research_source_pins':local,'native_truth_sha256':sha256(raw).hexdigest(),'archives':len(results),'native_semantic_and_intent_geometry_agreements':sum(c['agreement'] for v in results for c in v['checks']),'mismatches':sum(not c['agreement'] for v in results for c in v['checks']),'retained_secondary_parameter_vs_api_differences':sum(not v['secondary_parameter_vs_api']['raw_values_agree'] for v in results),'stale_secondary_display_caches':sum(not v['second_thickness']['cache_agrees_live_parameter'] for v in results),'secondary_activity_qualification':False,'complete_source_graphs':len(results),'actual_atom_body_owner_proofs':sum(v['source_owner_checks'] for v in results),'all_source_face_rings_match':all(v['derived_geometry']['all_directed_face_rings_match'] for v in results),'fully_decoded_features':0,'production_qualification':False,'native_output_acceptance':'not_established','results':results}
 args.output.mkdir(parents=True);(args.output/'Report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='results'}))


if __name__=='__main__':main()
