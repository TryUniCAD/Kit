import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import importlib
from pathlib import Path
import json
import subprocess
import sys

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--capture',type=Path,required=True);parser.add_argument('--output',type=Path);parser.add_argument('--case',choices=['A.SLDPRT','E.SLDPRT','B.SLDPRT']);parser.add_argument('--mutation',choices=['parent_alias','parent_swap','dimension_owner','dimension_role','parameter_override','negative_parameter','handle_roster','raw_fa0','raw_fa4','inverse_translation']);args=parser.parse_args();sys.path.insert(0,str(args.root/'src'))
from convert.api import open_document
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from interchange.Features.FeatureKinds import NativeFeature
from interchange.Features.FeatureOffsetPlane import OffsetPlane

EXPECTED={'A.SLDPRT':'74b6c008d945db24c6e299cc1412ccf16ac14774bc999d9f6735070d1d3efffe','E.SLDPRT':'2847dd23847bdc22fb7f9c0a33e00f60bae5921ea81303dd0e0665f709733c66','B.SLDPRT':'85f9c5e5559e6300705f028f0a926befac2671a5b8c0f715c5784e26ef57cf83'}
GUARDS={'parent_alias':'offset parent lacks its actual local principal root','parent_swap':'offset plane parent frame is outside the measured principal domain','dimension_owner':'typed model expected concrete schema one moLengthParameter_c','dimension_role':'offset distance lacks its proven positive driving parameter','parameter_override':'offset distance lacks its proven positive driving parameter','negative_parameter':'offset distance lacks its proven positive driving parameter','handle_roster':'offset distance requires exactly one actual handle','raw_fa0':'offset plane construction flags are outside the measured domain','raw_fa4':'offset plane construction flags are outside the measured domain','inverse_translation':'offset live source control contradicts complete parent or inverse placement'}


def one():
 raw=(args.capture/args.case).read_bytes()
 if sha256(raw).hexdigest()!=EXPECTED[args.case]:raise ValueError('Original source hash mismatch')
 module=importlib.import_module('convert.adapters.solidworks.Core.Planes.ReadOffsetSource');original=module.ReadNativeLink;changes=[]
 def changed(*values,**options):
  link=original(*values,**options);roots=IndexFeatures(link);planes=[node for node in roots.values() if node.ClassValue.NameValue=='moRefPlane_c' and getattr(node.FieldsValue.get('f6f8'),'ClassValue',None) and node.FieldsValue['f6f8'].ClassValue.NameValue=='moFaceRefPlnData_c']
  if len(planes)!=1:raise ValueError('Actual selected source roster differs')
  plane=planes[0];data=plane.FieldsValue['f6f8'];reference=data.FieldsValue['f90']['f58'];component=reference.FieldsValue['f58'];display=data.FieldsValue['f98'];dimension=display.FieldsValue['f850'][0]['o'].FieldsValue['ff0'];parameter=dimension.FieldsValue['f28']
  targets={
   'parent_alias':(component.FieldsValue,'owner',plane),
   'parent_swap':(reference.FieldsValue['ff0'],'f00',next(identity for identity,node in roots.items() if node.ClassValue.NameValue=='moRefPlane_c' and identity!=reference.FieldsValue['ff0']['f00'] and node.FieldsValue['f6f8'].ClassValue.NameValue=='moDefaultRefPlnData_c')),
   'dimension_owner':(dimension.FieldsValue,'f28',dimension),
   'dimension_role':(dimension.FieldsValue,'f68',1),
   'parameter_override':(parameter.FieldsValue,'f68',1),
   'negative_parameter':(parameter.FieldsValue,'f58',-parameter.FieldsValue['f58']),
   'handle_roster':(display.FieldsValue,'f850',display.FieldsValue['f850']*2),
   'raw_fa0':(data.FieldsValue,'fa0',1),
   'raw_fa4':(data.FieldsValue,'fa4',0),
   'inverse_translation':(data.FieldsValue['f20'],'f68',-data.FieldsValue['f20']['f68']),
  }
  fields,key,value=targets[args.mutation];old=fields[key];fields[key]=value;changes.append((fields,key,old));return link
 try:
  module.ReadNativeLink=changed
  doc=open_document(raw,source_format='solidworks.sldprt',include_brep=False,include_tessellation=False,strict=False)
 finally:
  module.ReadNativeLink=original
  for fields,key,old in changes:fields[key]=old
 diagnostics=[d for d in doc.diagnostics if d.code=='sldprt.offset_plane_semantics_unqualified']
 selected=[f for f in doc.feature_timeline if f.id=='sldprt:feature:36']
 if len(changes)!=1 or len(diagnostics)!=1 or len(selected)!=1 or not isinstance(selected[0].definition,NativeFeature) or any(isinstance(f.definition,OffsetPlane) for f in doc.feature_timeline):raise ValueError('Actual contradiction did not refuse atomically')
 actual=sha256(diagnostics[0].message.encode()).hexdigest();expected=sha256(GUARDS[args.mutation].encode()).hexdigest()
 if actual!=expected:raise ValueError('Exact guard hash differs '+actual)
 if (args.capture/args.case).read_bytes()!=raw:raise ValueError('Original source changed')
 return {'case':args.case,'mutation':args.mutation,'mutation_count':len(changes),'source_sha256':EXPECTED[args.case],'guard_sha256':actual,'expected_guard_sha256':expected,'native_definition_retained':True,'bound_definition_count':0,'source_custody_preserved':doc.metadata['solidworks_source_bytes']==raw,'research_unqualified':doc.metadata.get('kit.research_read_status')=='unqualified','byte_patching':False}


def run(job):
 case,mutation=job
 cmd=[sys.executable,str(Path(__file__).resolve()),'--root',str(args.root),'--capture',str(args.capture),'--case',case,'--mutation',mutation]
 proc=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
 if proc.returncode:raise ValueError('Child stderr hash '+sha256(proc.stderr.encode()).hexdigest())
 return json.loads(proc.stdout)


def main():
 if args.case:
  try:value={'success':True,'result':one()}
  except Exception as error:value={'success':False,'exception_type':type(error).__name__,'message_sha256':sha256(str(error).encode()).hexdigest()}
  print(json.dumps(value,sort_keys=True,allow_nan=False));return
 if args.output is None or args.output.exists():raise ValueError('Unused private output required')
 pins_path=args.root/'ReaderPins.json';pins=json.loads(pins_path.read_bytes());before={n:sha256((args.root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files']:raise ValueError('Frozen source pins differ')
 with ThreadPoolExecutor(max_workers=4) as executor:results=list(executor.map(run,[(case,mutation) for case in EXPECTED for mutation in GUARDS]))
 if before!={n:sha256((args.root/n).read_bytes()).hexdigest() for n in before}:raise ValueError('SDK source changed')
 report={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'source_files':len(before),'source_unchanged':True,'results':results,'native_calls':0,'raw_cad_egress':False,'full_document_json_egress':False,'fully_decoded_features':0}
 args.output.mkdir();(args.output/'Report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(json.dumps(report|{'private_report_sha256':sha256((args.output/'Report.json').read_bytes()).hexdigest()},sort_keys=True,allow_nan=False))


if __name__=='__main__':main()
