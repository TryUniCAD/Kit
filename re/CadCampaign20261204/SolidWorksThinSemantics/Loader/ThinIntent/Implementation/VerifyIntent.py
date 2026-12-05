import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from math import hypot,isclose
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

B=argparse.ArgumentParser();B.add_argument('--reader-root',type=Path,required=True);B.add_argument('--evidence-root',type=Path,required=True);B.add_argument('--output',type=Path,required=True);A=B.parse_args();HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(A.reader_root/'src'))
from convert.api import open_document
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureThinExt import ThinExtrude
from interchange.Enums.EnumValues import ParameterRole


def same(a,b):
 if type(a) in (float,int) and type(b) in (float,int):return isclose(a,b,abs_tol=1e-6,rel_tol=1e-9)
 if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b,strict=True))
 return a==b


def inspect(job):
 raw=job.pop('content');native=job.pop('native');prior=job.pop('prior');observations=[]
 for include in (True,False):
  doc=open_document(raw,source_format='solidworks.sldprt',include_brep=include,include_tessellation=False,strict=False);repeat=open_document(raw,source_format='solidworks.sldprt',include_brep=include,include_tessellation=False,strict=False)
  encoded=doc.to_json();digest=sha256(encoded.encode()).hexdigest()
  if digest!=sha256(repeat.to_json().encode()).hexdigest() or CadDocument.from_json(encoded)!=doc:raise ValueError('Document repeat or serialization differs')
  steps=[v for v in doc.feature_timeline if isinstance(v.definition,ThinExtrude)]
  if len(steps)!=1:raise ValueError(job['file']+': thin projection refused '+str([{'code':v.code,'message':v.message} for v in doc.diagnostics]))
  step=steps[0];definition=step.definition;sketch=next(v for v in doc.sketches if v.id==step.sketch_id);params={v.id:v for v in doc.parameters};controls=[params[i] for i in (definition.DepthParameterId,definition.FirstWallParameterId,definition.SecondWallParameterId)];length=params[sketch.parameter_ids[0]];nfeature=next(v for v in native['feature_tree'] if v['name']=='RecipeFeature');operation=nfeature['operation'];nprofile=next(v for v in native['sketches'] if v['name']==sketch.name);body=doc.bodies[0]
  if len(doc.parameters)!=4 or len(sketch.constraints)!=3 or len(sketch.entities)!=2 or sketch.closed_profile_entity_ids or step.parameter_ids!=tuple(v.id for v in controls):raise ValueError('Actual thin control/profile roster differs')
  if doc.metadata.get('kit.research_read_status')!='unqualified' or doc.metadata.get('solidworks_source_bytes')!=raw or step.OutputBodyIds!=(body.id,) or body.final_feature_id!=step.id:raise ValueError('Custody or output binding differs')
  for p in (*controls,length):
   if p.role!=ParameterRole.KDriving or p.provenance is None or p.attributes['typed_archive_owner']['internal_drive_state']!=0:raise ValueError('Source parameter driving proof differs')
  for p in controls:
   if p.owner_id!=step.id:raise ValueError('Thin control owner differs')
  if length.owner_id not in step.input_feature_ids:raise ValueError('Actual profile length owner differs')
  line=next(v for v in sketch.entities if v.id==definition.ProfileEntityId);geometry=line.geometry;frame=next(v for v in doc.support_planes if v.id==sketch.support_plane_id).transform
  pairs=[('live_depth_m',operation['depth1_m'],controls[0].value.value/1000),('live_first_wall_m',operation['thickness1_m'],controls[1].value.value/1000),('live_second_wall_m',operation['thickness2_m'],controls[2].value.value/1000),('wall_mode',operation['thin_type'],definition.WallMode),('axial_reversal',operation['reverse_direction'],definition.AxialReversed),('profile_length_mm',nprofile['entities'][0]['length_mm'],length.value.value),('actual_line_length_mm',nprofile['entities'][0]['length_mm'],hypot(geometry.end.x-geometry.start.x,geometry.end.y-geometry.start.y)),('saved_constraint_codes',sorted(v['type'] for v in nprofile['relations']),sorted(v.attributes['native_code'] for v in sketch.constraints)),('profile_normal_world',nprofile['normal_world'],[frame.z_axis.x,frame.z_axis.y,frame.z_axis.z]),('body_count',native['body_count'],len(doc.bodies))]
  if controls[2].attributes['native_display_cache_m']!=prior['second_thickness']['cached_metres'] or dict(step.attributes['native_thin_ancillary_fields'])!=prior['raw_ancillary_fields'] or step.attributes['native_d6_activity_qualified'] is not False:raise ValueError('Retained second/cache/ancillary state differs')
  if include:
   if doc.brep is None or doc.brep.bodies[0].design_body_id!=body.id:raise ValueError('Actual kernel body was not bound')
   box=body.topology.bounding_box
   pairs.extend([('intent_volume_mm3',native['volume_mm3'],body.topology.volume),('intent_centroid_mm',native['center_of_mass_mm'],body.attributes['solidworks.body_centroid_mm']),('intent_bounds_mm',native['bounds_mm'],[box.minimum.x,box.minimum.y,box.minimum.z,box.maximum.x,box.maximum.y,box.maximum.z])])
  elif doc.brep is not None or any(v is not None for v in (body.topology.volume,body.topology.surface_area,body.topology.bounding_box)) or body.attributes['thin_body_metrics_status']!='not_requested':raise ValueError('Unrequested geometry metrics are misclassified')
  checks=[{'subject':n,'native':x,'reader':y,'agreement':same(x,y)} for n,x,y in pairs]
  if not all(v['agreement'] for v in checks):raise ValueError(job['file']+': '+json.dumps([v for v in checks if not v['agreement']]))
  observations.append({'include_brep':include,'public_document_sha256':digest,'repeat_deterministic':True,'serialization_roundtrip':True,'definition':'ThinExtrude','parameter_owners':[{'name':p.name,'owner_id':p.owner_id,'id':p.id,'role':p.role.value,'value_mm':p.value.value,'source':dict(p.attributes['typed_archive_owner'])} for p in (*controls,length)],'constraint_count':len(sketch.constraints),'constraint_codes':[v.attributes['native_code'] for v in sketch.constraints],'native_body_atom_id':body.attributes['native_body_atom_id'],'native_kernel_body_id':body.attributes['native_kernel_body_id'],'source_body_binding':include,'metrics_status':body.attributes['thin_body_metrics_status'],'checks':checks,'qualification':'unqualified','fully_decoded_feature':False})
 return job|{'observations':observations}


def main():
 if A.output.exists():raise ValueError('Use unused output')
 pins_path=HERE/'ReaderPins.json';pins=json.loads(pins_path.read_text());before={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files']:raise ValueError('Frozen current SDK differs')
 native_path=HERE.parent.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';native_raw=native_path.read_bytes();closure=json.loads((HERE.parent.parent/'Evidence/Closure.json').read_text());expect={(v['configuration_sha256'],v['file']):v for v in closure['results']}
 if sha256(native_raw).hexdigest()!=closure['native_truth_sha256']:raise ValueError('Original independent native truth differs')
 jobs=[];bundles={}
 for c in json.loads(native_raw)['cases']:
  if c['recipe']!='extrude-thin':continue
  path=A.evidence_root/('Batch'+str(c['batch'])+'Bundles')/c['bundle_sha256'];bundles[path]=c['bundle_sha256']
  if sha256(path.read_bytes()).hexdigest()!=c['bundle_sha256']:raise ValueError('Native bundle differs')
  with zipfile.ZipFile(path) as z:
   for f in c['archives']:
    raw=z.read(f['file']);prior=expect[(c['configuration_sha256'],f['file'])]
    if sha256(raw).hexdigest()!=f['sha256'] or f['sha256']!=prior['sha256']:raise ValueError('Native member differs')
    jobs.append({'file':f['file'],'sha256':f['sha256'],'configuration_sha256':c['configuration_sha256'],'content':raw,'native':c['native'][f['file']],'prior':prior})
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn')) as executor:results=list(executor.map(inspect,jobs,chunksize=1))
 if before!={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']} or any(sha256(p.read_bytes()).hexdigest()!=h for p,h in bundles.items()) or sha256(native_path.read_bytes()).hexdigest()!=closure['native_truth_sha256']:raise ValueError('Source or original native inputs changed')
 checks=[v for r in results for o in r['observations'] for v in o['checks']];out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'native_truth_sha256':closure['native_truth_sha256'],'archives':len(results),'public_mode_reads':sum(len(v['observations']) for v in results),'native_comparison_agreements':sum(v['agreement'] for v in checks),'mismatches':sum(not v['agreement'] for v in checks),'live_source_parameter_records':len(results)*4,'native_body_bindings':len(results),'design_only_not_requested':len(results),'repeat_and_json_roundtrip':len(results)*2,'d6_activity_qualification':False,'native_output_acceptance':'not_established','fully_decoded_features':0,'native_calls':0,'results':results};A.output.mkdir();(A.output/'Report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'}))


if __name__=='__main__':main()
