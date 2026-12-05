import argparse
from hashlib import sha256
from pathlib import Path
import json

parser=argparse.ArgumentParser();parser.add_argument('--directory',type=Path,required=True);args=parser.parse_args()
FIELDS=('source','configurations','parameters','support_planes','sketches','selections','feature_timeline','bodies','brep','brep_payloads','meshes','capabilities','units','diagnostics','metadata','assembly')
META=('solidworks_source_semantic_sha256','solidworks_source_bytes','solidworks_source_sha256','solidworks_source_format_id','kit.research_read_status','solidworks.offset_plane_source_intent','solidworks.offset_plane_native_output_acceptance')
STAGE=('solidworks.offset_plane_source_intent','solidworks.offset_plane_native_output_acceptance')


def digest(value):return sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()


def norm(data):
 for name,identity in [('feature_timeline','sldprt:feature:36'),('parameters','sldprt:parameter:36:offset_mm'),('support_planes','sldprt:plane:36')]:
  records=data[name]['$tuple']
  if sum(row['id']==identity for row in records)!=1:raise ValueError('Selected record roster differs')
  data[name]['$tuple']=[row for row in records if row['id']!=identity]
 for name in STAGE:data['metadata'].pop(name,None)
 return data


results=[]
for case in ('A.SLDPRT','E.SLDPRT','B.SLDPRT'):
 for mode in ('design','brep'):
  candidate_path=args.directory/('candidate-'+case+'-'+mode+'.document.private.json');baseline_path=args.directory/('baseline-'+case+'-'+mode+'.document.private.json')
  candidate=norm(json.loads(candidate_path.read_bytes()));baseline=norm(json.loads(baseline_path.read_bytes()))
  top=[name for name in FIELDS if candidate.get(name)!=baseline.get(name)]
  knownmeta=[{'field':name,'candidate_value_sha256':digest(candidate['metadata'].get(name)),'baseline_value_sha256':digest(baseline['metadata'].get(name)),'candidate_type':type(candidate['metadata'].get(name)).__name__,'baseline_type':type(baseline['metadata'].get(name)).__name__} for name in META if candidate['metadata'].get(name)!=baseline['metadata'].get(name)]
  unknownmeta=sum(candidate['metadata'].get(name)!=baseline['metadata'].get(name) for name in set(candidate['metadata'])|set(baseline['metadata']) if name not in META)
  unknowntop=sum(candidate.get(name)!=baseline.get(name) for name in set(candidate)|set(baseline) if name not in FIELDS)
  results.append({'case':case,'geometry_mode':mode,'different_top_field_enums':top,'unknown_top_difference_count':unknowntop,'different_known_metadata':knownmeta,'unknown_metadata_difference_count':unknownmeta,'candidate_file_sha256':sha256(candidate_path.read_bytes()).hexdigest(),'baseline_file_sha256':sha256(baseline_path.read_bytes()).hexdigest()})
print(json.dumps({'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'results':results,'native_calls':0,'raw_cad_egress':False,'full_document_json_egress':False},sort_keys=True,allow_nan=False))
