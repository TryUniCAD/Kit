import collections
from collections.abc import Mapping
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT=Path('C:/Users/jdhar/.kit/campaigns/CadCampaign20261204/Sdk-d38d3609-Reference1938')
CAPTURE=Path('C:/Users/jdhar/.kit/campaigns/CadCampaign20261204/ReferencePilot1919/Capture/plane-offset-discovery-0')
sys.path[:0]=[str(ROOT/'src'),str(Path(__file__).resolve().parent)]
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan


def reference(node):
 return {'class':node.ClassValue.NameValue,'schema':getattr(node.ClassValue,'SchemaValue',None),'index':node.IndexValue,'start':node.StartOffset,'end':node.EndOffset}


def filtered(value,depth=0):
 if isinstance(value,ArchiveNode):return {'ref':reference(value)}
 if value is None or type(value) in (bool,int,float):return value
 if type(value) is str:return {'text_length':len(value),'text_sha256':sha256(value.encode()).hexdigest()}
 if type(value) in (bytes,bytearray):return {'bytes_length':len(value),'bytes_sha256':sha256(value).hexdigest()}
 if depth>7:return {'depth_limit':True}
 if isinstance(value,Mapping):
  if len(value)>500:raise ValueError('mapping limit')
  return {k:filtered(v,depth+1) for k,v in value.items() if type(k)is str and re.fullmatch('[A-Za-z0-9_]+',k)}
 if isinstance(value,(list,tuple)):
  if len(value)>500:raise ValueError('sequence limit')
  return [filtered(v,depth+1) for v in value]
 return {'unsupported_type':type(value).__name__}


def children(value):
 if isinstance(value,ArchiveNode):yield value
 elif isinstance(value,Mapping):
  for v in value.values():yield from children(v)
 elif isinstance(value,(list,tuple)):
  for v in value:yield from children(v)


from ReadOffsetGraph import ReadOffsetGraph
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadDatumFrame import ReadDatumFrame


def digest(link):
 return sha256(json.dumps([{'index':e.IndexValue,'node':reference(e.EntryValue),'fields':filtered(e.EntryValue.FieldsValue)} for e in link.ResolvedValue.MapValue.EntriesValue if isinstance(e.EntryValue,ArchiveNode)],sort_keys=True,allow_nan=False).encode()).hexdigest()


def inspect(path,native):
 raw=path.read_bytes();archive=SldprtArchive.from_bytes(raw);out={'file':path.name,'source_sha256':sha256(raw).hexdigest()}
 try:
  link=ReadOffsetGraph(archive);second=ReadOffsetGraph(archive);nodes=IndexFeatures(link);plane=nodes[36];data=RequireNative(plane.FieldsValue.get('f6f8'),'moFaceRefPlnData_c');wrapper=NativeRecord(data.FieldsValue.get('f90'));support=RequireNative(wrapper.get('f58'),'moCompRefPlane_c');component=RequireNative(support.FieldsValue.get('f58'),'moUnitComponent_c');parent_id=NativeRecord(support.FieldsValue.get('ff0')).get('f00');parent=nodes[parent_id];parent_frame,parent_axis=ReadDatumFrame(parent)
  display=RequireNative(data.FieldsValue.get('f98'),'moDisplayDistanceDim_c');handles=NativeRows(display.FieldsValue.get('f850'));handle=RequireNative(handles[0].get('o'),'moFeatureDimHandle_c');dimension=RequireNative(handle.FieldsValue.get('ff0'),'ParallelPlaneDistanceDim_c');parameter=RequireNative(dimension.FieldsValue.get('f28'),'moLengthParameter_c')
  conditions={'complete_config':link.ConfigValue.ReportValue.get('completed') is True,'complete_resolved':link.ResolvedValue.ReportValue.get('completed') is True,'repeat':digest(link)==digest(second),'selected_root':plane.ClassValue.NameValue=='moRefPlane_c' and plane.FieldsValue.get('f08')==36,'actual_component_part_alias':component.FieldsValue.get('owner') is link.ConfigValue.RootValue,'parent_is_indexed_root':parent.FieldsValue.get('f08')==parent_id,'one_offset_handle':len(handles)==1,'handle_is_local':handle.FieldsValue.get('fe8') is None and handle.FieldsValue.get('f100') is None,'dimension_driving':dimension.FieldsValue.get('f68')==0,'parameter_no_override':parameter.FieldsValue.get('f68')==0,'live_value_matches_native':abs(parameter.FieldsValue['f58']*1000-native['live_parameter_system_value']*1000)<1e-8,'same_authored_parameter_label':ReadNativeName(parameter)=='offset_mm','native_api_driving_state':native['live_parameter_driven_state']==2}
  objects={'feature':plane,'geometry':data,'support_reference':support,'self_component':component,'parent':parent,'display':display,'handle':handle,'dimension':dimension,'parameter':parameter}
  out.update({'success':True,'graph_sha256':digest(link),'checks':conditions,'owner_proof_complete':all(conditions.values()),'native_definition':native,'source_plane_wrapper':filtered(wrapper),'source_ancillary_fields':{k:filtered(v) for k,v in data.FieldsValue.items() if k not in ('f90','f98')},'objects':{k:reference(v)|{'span':dict(NativeNodeSpan(link,v)),'fields':filtered(v.FieldsValue)} for k,v in objects.items()},'live_parameter_metres':parameter.FieldsValue.get('f58'),'parent_persistent_identity':parent_id,'parent_axis':parent_axis,'parent_frame':{'origin':parent_frame.OriginValue,'u':parent_frame.AxisU,'v':parent_frame.AxisV,'normal':parent_frame.NormalValue},'root_ids':sorted(nodes)})
 except Exception as error:
  text=str(error);out.update({'success':False,'exception_type':type(error).__name__,'message_sha256':sha256(text.encode()).hexdigest(),'class_tokens':sorted(set(re.findall(r'\b(?:mo|sg|mg)[A-Za-z0-9_]+\b',text)))})
 if sha256(path.read_bytes()).hexdigest()!=out['source_sha256']:raise ValueError('Original source changed')
 return out

measurement=CAPTURE/'measurements.json';measurement_raw=measurement.read_bytes()
if sha256(measurement_raw).hexdigest()!='af7dc0e31f7a2b7c94040204a3e20fe3a48062a3f2070480a17483f3cc890ab0':raise ValueError('Native measurement differs')
native=json.loads(measurement_raw)['observations']['reopened_files'];results=[]
for name in ('A.SLDPRT','E.SLDPRT','B.SLDPRT'):
 definition=native[name]['reference']['definition'];subset={k:definition[k] for k in ('type','type2','distance_m','reverse_direction','selection_count','constraints')};bindings=[v for v in native[name]['parameter_bindings'] if v['name']=='offset_mm']
 if len(bindings)!=1:raise ValueError('Native offset parameter roster differs')
 subset.update({'live_parameter_system_value':bindings[0]['system_value'],'live_parameter_driven_state':bindings[0]['driven_state']});results.append(inspect(CAPTURE/name,subset))
report={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'research_grammar_sha256':sha256((Path(__file__).resolve().parent/'ReadOffsetGraph.py').read_bytes()).hexdigest(),'sdk_revision':'d38d36090b265ea81e23c3f978336241485cecbd','native_measurement_sha256':sha256(measurement_raw).hexdigest(),'production_edits':0,'raw_cad_egress':False,'full_document_json_egress':False,'native_calls':0,'fully_decoded_features':0,'samples':results}
if measurement.read_bytes()!=measurement_raw:raise ValueError('Native measurement changed')
print(json.dumps(report,sort_keys=True,allow_nan=False))
