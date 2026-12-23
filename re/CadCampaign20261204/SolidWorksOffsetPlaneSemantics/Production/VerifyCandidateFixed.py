import argparse
from collections.abc import Mapping
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import importlib
import json
from pathlib import Path
import subprocess
import sys

P=argparse.ArgumentParser();P.add_argument('--root',type=Path,required=True);P.add_argument('--capture',type=Path);P.add_argument('--output',type=Path);P.add_argument('--action',choices=['document','graph','negative']);P.add_argument('--source',type=Path);P.add_argument('--include-brep',action='store_true');A=P.parse_args();sys.path.insert(0,str(A.root/'src'))
from convert.api import open_document
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.Commands.CheckFeatures import CheckFeatures as CheckCommandFeatures
from convert.adapters.freecad.Adapter import CheckFeatures as CheckFreecadFeatures
from interchange.document.Models.DocumentModel import CadDocument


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




def digest(link):
 return sha256(json.dumps([{'index':e.IndexValue,'node':reference(e.EntryValue),'fields':filtered(e.EntryValue.FieldsValue)} for e in link.ResolvedValue.MapValue.EntriesValue if isinstance(e.EntryValue,ArchiveNode)],sort_keys=True,allow_nan=False).encode()).hexdigest()


def refused(call):
 try:call()
 except Exception as error:return {'refused':True,'exception_type':type(error).__name__,'message_sha256':sha256(str(error).encode()).hexdigest()}
 return {'refused':False}


def action():
 raw=A.source.read_bytes();base={'source_sha256':sha256(raw).hexdigest(),'file':A.source.name}
 if A.action=='document':
  doc=open_document(raw,source_format='solidworks.sldprt',include_brep=A.include_brep,include_tessellation=False,strict=False);encoded=doc.to_json();repeat=open_document(raw,source_format='solidworks.sldprt',include_brep=A.include_brep,include_tessellation=False,strict=False)
  if encoded!=repeat.to_json() or CadDocument.from_json(encoded)!=doc:raise ValueError('Public document is not deterministic or serializable')
  stripped=replace(doc,metadata={});native_gates=[SldprtWriter().supports(d,BytesIO()) for d in (doc,stripped)]
  if any(native_gates):raise ValueError('Native writer admitted offset source')
  return base|{'include_brep':A.include_brep,'public_document_sha256':sha256(encoded.encode()).hexdigest(),'public_json_bytes':len(encoded.encode()),'repeat_and_roundtrip':True,'native_writer_admission':native_gates,'command_gates':[refused(lambda d=d:CheckCommandFeatures(d)) for d in (doc,stripped)],'freecad_accounting_gates':[refused(lambda d=d:CheckFreecadFeatures(d)) for d in (doc,stripped)],'research_unqualified_marker':doc.metadata.get('kit.research_read_status')=='unqualified','definitions':[type(f.definition).__name__ for f in doc.feature_timeline]}
 archive=SldprtArchive.from_bytes(raw);link=ReadNativeLink(archive,0,ReadSource=True);roots=IndexFeatures(link);plane=roots[36];data=plane.FieldsValue['f6f8'];wrapper=data.FieldsValue['f90'];support=wrapper['f58'];component=support.FieldsValue['f58'];display=data.FieldsValue['f98'];handle=display.FieldsValue['f850'][0]['o'];dimension=handle.FieldsValue['ff0'];parameter=dimension.FieldsValue['f28'];parent_id=support.FieldsValue['ff0']['f00']
 if support.ClassValue.NameValue!='moCompRefPlane_c' or component.FieldsValue.get('owner') is not link.ConfigValue.RootValue or parent_id not in roots or dimension.FieldsValue['f68']!=0 or parameter.FieldsValue['f68']!=0:raise ValueError('Source owner chain differs')
 if A.action=='graph':
  second=ReadNativeLink(archive,0,ReadSource=True)
  if digest(link)!=digest(second):raise ValueError('Source graph repeat differs')
  summaries={}
  for n,g in [('config',link.ConfigValue),('resolved',link.ResolvedValue)]:
   r=g.ReportValue
   if not r['completed'] or r['missing_schemas'] or r['provisional_schemas']:raise ValueError('Source grammar report is incomplete')
   summaries[n]={'completed':r['completed'],'missing_schemas':list(r['missing_schemas']),'provisional_schemas':list(r['provisional_schemas']),'native_byte_fields':[{k:v for k,v in f.items() if k!='typed_values'} for f in r['native_byte_fields']]}
  return base|{'graph_sha256':digest(link),'reports':summaries,'root_count':len(link.ResolvedValue.RootsValue),'map_counter':link.ResolvedValue.MapValue.CounterValue,'inherited_map_counter':link.ResolvedValue.MapBase,'parameter_value_m':parameter.FieldsValue['f58'],'dimension_id':dimension.FieldsValue['f50'],'parameter_node':parameter.IndexValue,'parent_id':parent_id,'actual_part_alias':True,'cold':refused(lambda:ReadNativeLink(archive,0,ReadSource=False))}
 module=importlib.import_module('convert.adapters.solidworks.Archive.Resolved.ReadResolvedMut');original=module.ReadBodyMut;mutated=[];observed=[];pinfile=A.root/'ReaderPins.json';pins=json.loads(pinfile.read_text());source_before={n:sha256((A.root/n).read_bytes()).hexdigest() for n in pins['files']}
 if source_before!=pins['files']:raise ValueError('Negative probe source pins differ')
 class GuardPath(list):
  def append(self,name):
   if name=='plane wrapper requires its actual datum':
    schemas=context_value.UsageValue.SchemaPath
    if any(n not in ('moRefPlane_c','moFaceRefPlnData_c','moFaceRefPlnData_c.OffsetPlaneRef') for n in schemas):raise ValueError('Unexpected guard schema path')
    observed.append({'guard_id':'offset_parent_class','target_field':'f58','schema_path':list(schemas),'field_path':[n for n in self if n in ('f6f8','f90','resolved_saved_layout','Branch')]})
   super().append(name)
 context_value=None
 def wrong_parent(context,reader,node):
  nonlocal context_value
  original(context,reader,node)
  if node.IndexValue==support.IndexValue:
   mutated.append((node,node.ClassValue));node.ClassValue=RuntimeClass('moNodeName_c',1);context_value=context;context.UsageValue.FieldPath=GuardPath(context.UsageValue.FieldPath)
 try:
  module.ReadBodyMut=wrong_parent;bad=refused(lambda:ReadNativeLink(archive,0,ReadSource=True))
 finally:
  module.ReadBodyMut=original
  for node,descriptor in mutated:node.ClassValue=descriptor
 expected=sha256('unsupported SOLIDWORKS native field path plane wrapper requires its actual datum'.encode()).hexdigest()
 if len(mutated)!=1 or len(observed)!=1 or not bad['refused'] or bad['exception_type']!='BodyUnsupported' or bad['message_sha256']!=expected or observed[0]['schema_path'][-1]!='moFaceRefPlnData_c.OffsetPlaneRef' or 'f90' not in observed[0]['field_path']:raise ValueError('Actual wrong parent class did not reach its specific guard')
 wrong_version=refused(lambda:ReadNativeLink(replace(archive,format_version=3),0,ReadSource=True));cold=refused(lambda:ReadNativeLink(archive,0,ReadSource=False));source_unchanged=source_before=={n:sha256((A.root/n).read_bytes()).hexdigest() for n in pins['files']};input_unchanged=A.source.read_bytes()==raw
 if not wrong_version['refused'] or not cold['refused'] or not source_unchanged or not input_unchanged:raise ValueError('Contradiction or immutable input check differs')
 return base|{'actual_decoded_graph_parent_class_contradiction':bad,'mutation_count':len(mutated),'guard_observation':observed[0],'source_pin_count':len(source_before),'source_pins_unchanged':source_unchanged,'input_pins_unchanged':input_unchanged,'wrong_parsed_container_version':wrong_version,'cold_context':cold,'source_after_sha256':sha256(A.source.read_bytes()).hexdigest(),'byte_patching':False,'saved_invalid_file_claim':False}


def run_job(job):
 root,path,mode,include=job;args=[sys.executable,str(Path(__file__).resolve()),'--root',str(root),'--source',str(path),'--action',mode]
 if include:args.append('--include-brep')
 result=subprocess.run(args,capture_output=True,text=True,timeout=60)
 if result.returncode:raise ValueError('Child component process failed: '+sha256(result.stderr.encode()).hexdigest())
 data=json.loads(result.stdout)
 if not data.get('success'):raise ValueError('Child reported refusal: '+json.dumps(data,sort_keys=True))
 return {'reader':'candidate' if root==A.root else 'baseline','action':mode,**data['result']}


def main():
 if A.action:
  try:value={'success':True,'result':action()}
  except Exception as error:value={'success':False,'exception_type':type(error).__name__,'message_sha256':sha256(str(error).encode()).hexdigest()}
  print(json.dumps(value,sort_keys=True,allow_nan=False));return
 if A.output is None or A.capture is None or A.output.exists():raise ValueError('Use unused output and explicit original capture path')
 pins_path=A.root/'ReaderPins.json';pins=json.loads(pins_path.read_text());before={n:sha256((A.root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files']:raise ValueError('Candidate source pins differ')
 baseline=A.output.parent/(A.output.name+'BaselineSource')
 if baseline.exists():raise ValueError('Use unused baseline source')
 prior=json.loads((A.root/'Verification/PriorReaderPins.json').read_text());saved='src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Saved/SavedLayouts.py'
 for n,h in prior['files'].items():
  raw=(A.root/'Verification/PriorSavedLayouts.py').read_bytes() if n==saved else (A.root/n).read_bytes()
  if sha256(raw).hexdigest()!=h:raise ValueError('Baseline source pins differ')
  p=baseline/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 hashes={n:sha256((A.capture/n).read_bytes()).hexdigest() for n in ('A.SLDPRT','E.SLDPRT','B.SLDPRT')}
 expected={'A.SLDPRT':'74b6c008d945db24c6e299cc1412ccf16ac14774bc999d9f6735070d1d3efffe','E.SLDPRT':'2847dd23847bdc22fb7f9c0a33e00f60bae5921ea81303dd0e0665f709733c66','B.SLDPRT':'85f9c5e5559e6300705f028f0a926befac2671a5b8c0f715c5784e26ef57cf83'}
 if hashes!=expected:raise ValueError('Original pilot archive roster differs')
 measurement=A.capture/'measurements.json';truth_raw=measurement.read_bytes()
 if sha256(truth_raw).hexdigest()!='af7dc0e31f7a2b7c94040204a3e20fe3a48062a3f2070480a17483f3cc890ab0':raise ValueError('Independent native measurement differs')
 truth=json.loads(truth_raw)['observations']['reopened_files'];jobs=[(root,A.capture/name,'document',include) for root in (A.root,baseline) for name in hashes for include in (False,True)]+[(A.root,A.capture/name,mode,False) for name in hashes for mode in ('graph','negative')]
 with ThreadPoolExecutor(max_workers=4) as executor:results=list(executor.map(run_job,jobs))
 public={(r['reader'],r['file'],r['include_brep']):r for r in results if r['action']=='document'}
 for name in hashes:
  for include in (False,True):
   if public[('candidate',name,include)]['public_document_sha256']!=public[('baseline',name,include)]['public_document_sha256']:raise ValueError('Public source document changed')
 expected_graphs={'A.SLDPRT':'19d48ae1fbb90a374c92d1c7693c448d98b305f5e8d306453886ec611459f4b9','E.SLDPRT':'3bec7b15d9fa3cf94d79742123ca3ec13ed6e949230f24dc2805939c6b06cee9','B.SLDPRT':'e9acfb0e7862d5c07302f8473b371c1c951a04ba558bebd93608b577a1a84f45'}
 native_comparisons=[]
 for row in results:
  if row['action']!='graph':continue
  matches=[p for p in truth[row['file']]['parameter_bindings'] if p['name']=='offset_mm']
  if len(matches)!=1 or row['graph_sha256']!=expected_graphs[row['file']] or not row['cold']['refused']:raise ValueError('Frozen graph, native control or cold refusal differs')
  value=matches[0]['system_value'];agreement=abs(value-row['parameter_value_m'])<1e-12 and matches[0]['driven_state']==2
  if not agreement:raise ValueError('Live source parameter differs from independent native control')
  native_comparisons.append({'file':row['file'],'source_metres':row['parameter_value_m'],'native_metres':value,'native_api_driven_state':matches[0]['driven_state'],'agreement':agreement})
 if before!={n:sha256((A.root/n).read_bytes()).hexdigest() for n in before} or hashes!={n:sha256((A.capture/n).read_bytes()).hexdigest() for n in hashes} or measurement.read_bytes()!=truth_raw:raise ValueError('Source or original inputs changed')
 out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'candidate_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'accepted_base_revision':pins['git_head_at_snapshot'],'candidate_source_files':len(before),'baseline_source_files':len(prior['files']),'original_archives':3,'public_mode_comparisons':6,'public_json_byte_identical':True,'native_comparisons':native_comparisons,'native_measurement_sha256':sha256(truth_raw).hexdigest(),'native_calls':0,'writer_outputs':0,'raw_cad_egress':False,'full_document_json_egress':False,'fully_decoded_features':0,'semantic_opaque_counter':'not provided; fixed native fields remain explicit','results':results};A.output.mkdir();(A.output/'Report.json').write_text(json.dumps(out,indent=2)+'\n')
 summary={'schema_version':1,'inspector_sha256':out['inspector_sha256'],'candidate_pins_sha256':out['candidate_pins_sha256'],'accepted_base_revision':out['accepted_base_revision'],'candidate_source_files':out['candidate_source_files'],'baseline_source_files':out['baseline_source_files'],'original_archives':3,'public_mode_comparisons':6,'public_json_byte_identical':True,'native_calls':0,'writer_target_outputs':0,'raw_cad_egress':False,'full_document_json_egress':False,'fully_decoded_features':0,'semantic_opaque_counter_available':False,'private_report_sha256':sha256((A.output/'Report.json').read_bytes()).hexdigest(),'public_checks':[],'graph_checks':[],'negative_checks':[],'native_comparisons':native_comparisons}
 for name in ('A.SLDPRT','E.SLDPRT','B.SLDPRT'):
  for include in (False,True):
   c=public[('candidate',name,include)];b=public[('baseline',name,include)]
   summary['public_checks'].append({'case_label':name,'include_brep':include,'before_sha256':b['public_document_sha256'],'after_sha256':c['public_document_sha256'],'byte_identical':b['public_document_sha256']==c['public_document_sha256'],'repeat_and_roundtrip':c['repeat_and_roundtrip'] and b['repeat_and_roundtrip'],'native_writer_admitted':any(c['native_writer_admission']),'command_refused':all(x['refused'] for x in c['command_gates']),'freecad_accounting_refused':all(x['refused'] for x in c['freecad_accounting_gates'])})
  g=next(x for x in results if x['action']=='graph' and x['file']==name);n=next(x for x in results if x['action']=='negative' and x['file']==name)
  summary['graph_checks'].append({'case_label':name,'source_sha256':g['source_sha256'],'graph_sha256':g['graph_sha256'],'complete_config':g['reports']['config']['completed'],'complete_resolved':g['reports']['resolved']['completed'],'missing_schema_count':sum(len(v['missing_schemas']) for v in g['reports'].values()),'provisional_schema_count':sum(len(v['provisional_schemas']) for v in g['reports'].values()),'fixed_native_field_count':sum(f['length_rule']=='fixed_native_field' for v in g['reports'].values() for f in v['native_byte_fields']),'typed_binary64_field_count':sum(f['length_rule']=='count_times_native_binary64_width' for v in g['reports'].values() for f in v['native_byte_fields']),'root_count':g['root_count'],'map_counter':g['map_counter'],'inherited_map_counter':g['inherited_map_counter'],'parent_id':g['parent_id'],'dimension_id':g['dimension_id'],'parameter_node':g['parameter_node'],'actual_part_alias':g['actual_part_alias']})
  summary['negative_checks'].append({'case_label':name,'mutation_count':n['mutation_count'],'exception_type':n['actual_decoded_graph_parent_class_contradiction']['exception_type'],'message_sha256':n['actual_decoded_graph_parent_class_contradiction']['message_sha256'],'guard_id':n['guard_observation']['guard_id'],'target_field':n['guard_observation']['target_field'],'schema_path':n['guard_observation']['schema_path'],'field_path':n['guard_observation']['field_path'],'source_pin_count':n['source_pin_count'],'source_pins_unchanged':n['source_pins_unchanged'],'input_pins_unchanged':n['input_pins_unchanged'],'wrong_version_refused':n['wrong_parsed_container_version']['refused'],'cold_context_refused':n['cold_context']['refused'],'byte_patching':False})
 print(json.dumps(summary,sort_keys=True,allow_nan=False))


if __name__=='__main__':main()
