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


from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Resolved.ReadResolvedMut import ReadResolvedMut


def inspect(path):
 raw=path.read_bytes();archive=SldprtArchive.from_bytes(raw);config_name='Contents/Config-0';resolved_name=config_name+'-ResolvedFeatures'
 header=ReadHeaderGraph(archive.require(config_name+'-ModelHeader'),19000)
 config=ReadConfigMut(archive.require(config_name),19000,header)
 manager=ReadCmgrMut(archive.require('Contents/CMgr'),19000)
 context=MakeLinkContext(config,manager);allocated=[]
 def make_node(descriptor):
  node=ArchiveNode(descriptor,{});allocated.append(node);return node
 out={'file':path.name,'source_sha256':sha256(raw).hexdigest(),'config_complete':config.ReportValue.get('completed')}
 try:
  graph=ReadResolvedMut(archive.require(resolved_name),19000,config.MapValue,context,ReadSource=True,NodeMaker=make_node)
  out['resolved_complete']=graph.ReportValue.get('completed')
 except Exception as error:
  text=str(error);out['resolved_complete']=False
  out['failure']={'exception_type':type(error).__name__,'message_sha256':sha256(text.encode()).hexdigest(),'class_tokens':sorted(set(re.findall(r'\b(?:mo|sg|mg)[A-Za-z0-9_]+\b',text)))}
 nodes=[e.EntryValue for e in config.MapValue.EntriesValue if isinstance(e.EntryValue,ArchiveNode)]+allocated
 seen=set();rows=[]
 for n in nodes:
  if id(n) in seen:continue
  seen.add(id(n))
  if not any(t in n.ClassValue.NameValue for t in ('Dim','Parameter','RefPln','PlaneGeom','RefPlane','FeatureRefWrapper')):continue
  r=reference(n)|{'completed':n.EndOffset is not None,'fields':filtered(n.FieldsValue)}
  r['stream']=config_name if any(e.EntryValue is n for e in config.MapValue.EntriesValue) else resolved_name
  rows.append(r)
 out.update({'partial_diagnostic_only':True,'allocated_resolved_nodes':len(allocated),'selected_node_count':len(rows),'selected_nodes':rows,'last_allocations':[reference(n) for n in allocated[-8:]],'resolved_input_sha256':sha256(archive.require(resolved_name)).hexdigest()})
 if sha256(path.read_bytes()).hexdigest()!=out['source_sha256']:raise ValueError('source changed')
 return out

result={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'sdk_revision':'d38d36090b265ea81e23c3f978336241485cecbd','partial_graph_not_complete_proof':True,'raw_cad_egress':False,'full_document_json_egress':False,'native_calls':0,'fully_decoded_features':0,'samples':[inspect(CAPTURE/name) for name in ('A.SLDPRT','E.SLDPRT','B.SLDPRT')]}
print(json.dumps(result,sort_keys=True,allow_nan=False))
