import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

P=argparse.ArgumentParser();P.add_argument('--reader-root',type=Path,required=True);P.add_argument('--evidence-root',type=Path,required=True);P.add_argument('--output',type=Path,required=True);A=P.parse_args();HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(A.reader_root/'src'))
from convert.api import open_document
from interchange.Features.FeatureThinExt import ThinExtrude


def export_one(job):
 raw=job.pop('content');doc=open_document(raw,source_format='solidworks.sldprt',include_brep=True,include_tessellation=False,strict=False);step=next(v for v in doc.feature_timeline if isinstance(v.definition,ThinExtrude));definition=step.definition;sketch=next(v for v in doc.sketches if v.id==step.sketch_id);frame=next(v for v in doc.support_planes if v.id==sketch.support_plane_id);body=doc.bodies[0];box=body.topology.bounding_box;entities=[]
 for entity in sketch.entities:
  geometry=entity.geometry
  values={'start_xy_mm':[geometry.start.x,geometry.start.y],'end_xy_mm':[geometry.end.x,geometry.end.y]} if entity.id==definition.ProfileEntityId else {'point_xy_mm':[geometry.point.x,geometry.point.y]}
  entities.append({'id':entity.id,'kind':str(entity.kind),'construction':entity.construction,'fixed':entity.fixed,**values,'source_origin_feature_id':entity.attributes.get('native_origin_feature_id')})
 parameters=[]
 for p in doc.parameters:
  if p.name not in ('D1','D5','D6','length_mm'):raise ValueError('Unexpected parameter name in sanitized export')
  parameters.append({'id':p.id,'name':p.name,'owner_id':p.owner_id,'role':p.role.value,'value_mm':p.value.value,'source_owner':dict(p.attributes['typed_archive_owner']),'saved_display_cache_m':p.attributes['native_display_cache_m']})
 return job|{'feature_id':step.id,'profile_feature_id':step.input_feature_ids[0],'profile_sketch_id':sketch.id,'definition':{'type':'ThinExtrude','DepthParameterId':definition.DepthParameterId,'FirstWallParameterId':definition.FirstWallParameterId,'SecondWallParameterId':definition.SecondWallParameterId,'ProfileEntityId':definition.ProfileEntityId,'WallMode':definition.WallMode,'AxialReversed':definition.AxialReversed},'parameters':parameters,'profile_entities':entities,'saved_constraints':[{'id':v.id,'kind':v.kind,'parameter_id':v.parameter_id,'references':[{'entity_id':a.entity_id,'point':a.point} for a in v.references],'native_code':v.attributes['native_code']} for v in sketch.constraints],'support_frame':{k:[getattr(frame.transform,k).x,getattr(frame.transform,k).y,getattr(frame.transform,k).z] for k in ('origin','x_axis','y_axis','z_axis')},'body':{'id':body.id,'final_feature_id':body.final_feature_id,'source_atom_id':body.attributes['native_body_atom_id'],'source_kernel_id':body.attributes['native_kernel_body_id'],'face_count':body.topology.face_count,'edge_count':body.topology.edge_count,'vertex_count':body.topology.vertex_count,'volume_mm3':body.topology.volume,'center_of_mass_mm':list(body.attributes['solidworks.body_centroid_mm']),'bounds_mm':[box.minimum.x,box.minimum.y,box.minimum.z,box.maximum.x,box.maximum.y,box.maximum.z]},'unclassified_and_inactive_source_fields':dict(step.attributes['native_thin_ancillary_fields']),'qualification':'unqualified','d6_mode_activity_qualification':False,'d6_independent_edit_qualification':False,'native_output_acceptance':'not_established'}


def main():
 if A.output.exists():raise ValueError('Use unused output')
 pins_path=HERE/'ReaderPins.json';pins=json.loads(pins_path.read_text());before={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files']:raise ValueError('Frozen source differs')
 truth_path=HERE.parent.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';raw=truth_path.read_bytes()
 if sha256(raw).hexdigest()!='237fbc4e1e10b0912c81e8546eb4a8f438efa61c0d1af1e18542fcdd21049bde':raise ValueError('Native truth differs')
 jobs=[];bundles={}
 for c in json.loads(raw)['cases']:
  if c['recipe']!='extrude-thin':continue
  path=A.evidence_root/('Batch'+str(c['batch'])+'Bundles')/c['bundle_sha256'];bundles[path]=c['bundle_sha256']
  if sha256(path.read_bytes()).hexdigest()!=c['bundle_sha256']:raise ValueError('Original bundle differs')
  with zipfile.ZipFile(path) as z:
   for f in c['archives']:
    data=z.read(f['file'])
    if sha256(data).hexdigest()!=f['sha256']:raise ValueError('Original native member differs')
    jobs.append({'archive_sha256':f['sha256'],'configuration_sha256':c['configuration_sha256'],'content':data})
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn')) as executor:results=list(executor.map(export_one,jobs,chunksize=1))
 if before!={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']} or any(sha256(p.read_bytes()).hexdigest()!=h for p,h in bundles.items()):raise ValueError('Source or originals changed')
 out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'native_truth_sha256':sha256(raw).hexdigest(),'archives':len(results),'artifact_kind':'sanitized decoded intent and geometry report; not a native CAD file or fully qualified portable document','whitelist_export_only':True,'raw_native_bytes_or_private_property_values':False,'fully_decoded_features':0,'results':results};encoded=json.dumps(out,indent=2)+'\n'
 if any(s in encoded for s in ('C:/Users/','C:\\Users\\','/Users/','/home/','solidworks_source_bytes','record_data')):raise ValueError('Sanitized export contains forbidden source payload marker')
 A.output.write_text(encoded);print(json.dumps({'archives':len(results),'sha256':sha256(encoded.encode()).hexdigest(),'bytes':len(encoded.encode()),'raw_native_bytes':False,'fully_decoded_features':0}))


if __name__=='__main__':main()
