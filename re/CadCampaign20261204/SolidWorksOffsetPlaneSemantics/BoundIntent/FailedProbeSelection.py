import argparse
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--capture',type=Path,required=True);args=parser.parse_args();sys.path.insert(0,str(args.root/'src'))
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Planes.ReadOffsetSource import ReadOffsetGraph
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId

rows=[]
for case in ('A.SLDPRT','E.SLDPRT','B.SLDPRT'):
 raw=(args.capture/case).read_bytes();archive=SldprtArchive.from_bytes(raw);model=NativePartModel(archive,None)
 item={'case':case,'source_sha256':sha256(raw).hexdigest(),'configuration_id':model.active_configuration_id,'planes':[{'persistent_id':p.object_id,'principal':p.principal,'reference_ids':list(p.reference_ids),'native_offset':p.native_offset,'native_length':p.native_length} for p in model.planes],'feature_candidates':[]}
 for feature in model.features:
  if feature.object_id not in {p.object_id for p in model.planes}:continue
  kind=feature.kind if feature.kind in ('plane','Plane','RefPlane') else None
  class_name=feature.class_name if feature.class_name is None or re.fullmatch(r'(?:mo|sg|mg)[A-Za-z0-9_]{1,80}',feature.class_name) else None
  item['feature_candidates'].append({'persistent_id':feature.object_id,'native_kind_allowlisted':kind,'native_kind_sha256':sha256(feature.kind.encode()).hexdigest(),'class_allowlisted':class_name,'class_sha256':sha256((feature.class_name or '').encode()).hexdigest(),'dimension_count':len(feature.dimensions),'offset_dimension_count':sum(d.kind=='offset' for d in feature.dimensions),'native_offset':feature.native_offset,'native_length':feature.native_length})
 try:
  sources=ReadOffsetGraph(archive,model.active_configuration_id)
  item['typed_source']={'success':True,'selected_count':len(sources),'roots':[{'feature_id':NativeNodeId(s.FeatureValue),'parent_id':NativeNodeId(s.ParentValue),'feature_class':s.FeatureValue.ClassValue.NameValue,'geometry_class':s.GeometryValue.ClassValue.NameValue,'parameter_class':s.ParameterValue.ClassValue.NameValue,'feature_start':s.FeatureValue.StartOffset,'feature_end':s.FeatureValue.EndOffset,'geometry_start':s.GeometryValue.StartOffset,'geometry_end':s.GeometryValue.EndOffset,'parameter_start':s.ParameterValue.StartOffset,'parameter_end':s.ParameterValue.EndOffset,'parameter_object':s.ParameterValue.IndexValue,'distance_metres':s.ParameterValue.FieldsValue['f58']} for s in sources]}
 except Exception as error:item['typed_source']={'success':False,'exception_type':type(error).__name__,'message_sha256':sha256(str(error).encode()).hexdigest()}
 if (args.capture/case).read_bytes()!=raw:raise ValueError('Original source changed')
 rows.append(item)
print(json.dumps({'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'results':rows,'native_calls':0,'raw_cad_egress':False,'full_document_json_egress':False,'fully_decoded_features':0},sort_keys=True,allow_nan=False))
