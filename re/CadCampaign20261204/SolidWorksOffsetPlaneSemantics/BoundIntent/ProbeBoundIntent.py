import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import subprocess
import sys

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--capture',type=Path,required=True);parser.add_argument('--output',type=Path);parser.add_argument('--case',choices=['A.SLDPRT','E.SLDPRT','B.SLDPRT']);parser.add_argument('--include-brep',action='store_true');args=parser.parse_args()
sys.path.insert(0,str(args.root/'src'))
from convert.api import open_document
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.adapters.freecad.Adapter import CheckFeatures as CheckFreecad
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureOffsetPlane import OffsetPlane

EXPECTED={'A.SLDPRT':'74b6c008d945db24c6e299cc1412ccf16ac14774bc999d9f6735070d1d3efffe','E.SLDPRT':'2847dd23847bdc22fb7f9c0a33e00f60bae5921ea81303dd0e0665f709733c66','B.SLDPRT':'85f9c5e5559e6300705f028f0a926befac2671a5b8c0f715c5784e26ef57cf83'}


def one():
 raw=(args.capture/args.case).read_bytes()
 if sha256(raw).hexdigest()!=EXPECTED[args.case]:raise ValueError('Original source hash mismatch')
 doc=open_document(raw,source_format='solidworks.sldprt',include_brep=args.include_brep,include_tessellation=False,strict=False)
 encoded=doc.to_json();again=open_document(raw,source_format='solidworks.sldprt',include_brep=args.include_brep,include_tessellation=False,strict=False)
 if encoded!=again.to_json() or CadDocument.from_json(encoded)!=doc:raise ValueError('Repeat or serialization mismatch')
 bound=[f for f in doc.feature_timeline if isinstance(f.definition,OffsetPlane)]
 result={'case':args.case,'include_brep':args.include_brep,'original_sha256':EXPECTED[args.case],'public_sha256':sha256(encoded.encode()).hexdigest(),'repeat_and_roundtrip':True,'bound_count':len(bound),'refusal_diagnostic_count':sum(d.code=='sldprt.offset_plane_semantics_unqualified' for d in doc.diagnostics),'refusal_sha256':[sha256(d.message.encode()).hexdigest() for d in doc.diagnostics if d.code=='sldprt.offset_plane_semantics_unqualified'],'source_intent_verified':doc.metadata.get('solidworks.offset_plane_source_intent')=='bounded_verified'}
 if len(bound)!=1:return result
 step=bound[0];definition=step.definition
 param=next(p for p in doc.parameters if p.id==definition.OffsetParameterId)
 frame=next(f for f in doc.support_planes if f.id==definition.SupportPlaneId)
 try:CheckFreecad(doc);refused=False
 except ValueError:refused=True
 result.update({'feature_id':step.id,'parameter_id':param.id,'parameter_owner_id':param.owner_id,'parameter_role':param.role.value,'parameter_mm':param.value.value,'parent_plane_id':definition.ReferencePlaneId,'support_plane_id':definition.SupportPlaneId,'support_offset_parameter_id':frame.offset_parameter_id,'input_feature_ids':list(step.input_feature_ids),'frame':{k:[getattr(getattr(frame.transform,k),axis) for axis in ('x','y','z')] for k in ('origin','x_axis','y_axis','z_axis')},'native_writer_refused':not SldprtWriter().supports(doc,BytesIO()),'freecad_accounting_refused':refused,'research_status_unqualified':doc.metadata.get('kit.research_read_status')=='unqualified'})
 if (args.capture/args.case).read_bytes()!=raw:raise ValueError('Original source changed')
 return result


def run(job):
 case,include=job
 cmd=[sys.executable,str(Path(__file__).resolve()),'--root',str(args.root),'--capture',str(args.capture),'--case',case]
 if include:cmd.append('--include-brep')
 proc=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
 if proc.returncode:raise ValueError('Child stderr hash '+sha256(proc.stderr.encode()).hexdigest())
 return json.loads(proc.stdout)


def main():
 if args.case:
  try:result={'success':True,'result':one()}
  except Exception as error:result={'success':False,'exception_type':type(error).__name__,'message_sha256':sha256(str(error).encode()).hexdigest()}
  print(json.dumps(result,sort_keys=True,allow_nan=False));return
 if args.output is None or args.output.exists():raise ValueError('Unused private output required')
 pins_path=args.root/'ReaderPins.json';pins=json.loads(pins_path.read_bytes());before={n:sha256((args.root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files']:raise ValueError('Frozen source pins differ')
 with ThreadPoolExecutor(max_workers=4) as executor:results=list(executor.map(run,[(case,include) for case in EXPECTED for include in (False,True)]))
 if before!={n:sha256((args.root/n).read_bytes()).hexdigest() for n in before}:raise ValueError('SDK source changed')
 report={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'source_files':len(before),'source_unchanged':True,'results':results,'native_calls':0,'raw_cad_egress':False,'full_document_json_egress':False,'fully_decoded_features':0}
 args.output.mkdir();(args.output/'Report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(json.dumps(report|{'private_report_sha256':sha256((args.output/'Report.json').read_bytes()).hexdigest()},sort_keys=True,allow_nan=False))


if __name__=='__main__':main()
