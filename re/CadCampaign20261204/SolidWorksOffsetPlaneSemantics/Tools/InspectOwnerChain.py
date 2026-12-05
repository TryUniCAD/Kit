import collections
from collections.abc import Mapping
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT=Path('C:/Users/jdhar/.kit/campaigns/CadCampaign20261204/Sdk-d38d3609-Reference1938')
CAPTURE=Path('C:/Users/jdhar/.kit/campaigns/CadCampaign20261204/ReferencePilot1919/Capture/plane-offset-discovery-0')
sys.path.insert(0,str(ROOT/'src'))
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import NativePartModel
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


def inspect(path):
 raw=path.read_bytes();archive=SldprtArchive.from_bytes(raw)
 out={'file':path.name,'source_sha256':sha256(raw).hexdigest()}
 try:
  link=ReadNativeLink(archive,0,ReadSource=True)
 except Exception as error:
  text=str(error)
  out['typed_source_read']={'success':False,'exception_type':type(error).__name__,'message_sha256':sha256(text.encode()).hexdigest(),'class_tokens':sorted(set(re.findall(r'\b(?:mo|sg|mg)[A-Za-z0-9_]+\b',text)))}
  return out
 nodes=[e.EntryValue for e in link.ResolvedValue.MapValue.EntriesValue if isinstance(e.EntryValue,ArchiveNode)]
 index=IndexFeatures(link);plane=index[36]
 selected=[plane,index[2]]
 selected.extend(n for n in nodes if any(t in n.ClassValue.NameValue for t in ('Dim','Parameter','RefPln','PlaneGeom','RefPlane')))
 seen=set();rows=[]
 for n in selected:
  if id(n) in seen:continue
  seen.add(id(n));r=reference(n)|{'span':dict(NativeNodeSpan(link,n)),'fields':filtered(n.FieldsValue)}
  if n in (plane,index[2]):r['parents']=[reference(p) for p in ReadParents(n)]
  if n.ClassValue.NameValue.endswith('Parameter_c'):
   name=ReadNativeName(n);r['name_is_authored_offset']=name=='offset_mm';r['name_sha256']=sha256(name.encode()).hexdigest()
  rows.append(r)
 for report_name,report in [('config',link.ConfigValue.ReportValue),('resolved',link.ResolvedValue.ReportValue)]:
  out[report_name+'_parser']={k:filtered(report.get(k)) for k in ('completed','missing_schemas','provisional_schemas','offset','end','bytes_read') if k in report}
 out.update({'typed_source_read':{'success':True,'saved_source':link.SavedSource},'root_id_roster':[{'object_id':i,**reference(n)} for i,n in sorted(index.items())],'class_inventory':dict(sorted(collections.Counter(n.ClassValue.NameValue for n in nodes).items())),'selected_nodes':rows,'node_count':len(nodes)})
 if sha256(path.read_bytes()).hexdigest()!=out['source_sha256']:raise ValueError('source changed')
 return out

result={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'sdk_revision':'d38d36090b265ea81e23c3f978336241485cecbd','raw_cad_egress':False,'full_document_json_egress':False,'native_calls':0,'fully_decoded_features':0,'samples':[inspect(CAPTURE/name) for name in ('A.SLDPRT','E.SLDPRT','B.SLDPRT')]}
print(json.dumps(result,sort_keys=True,allow_nan=False))
