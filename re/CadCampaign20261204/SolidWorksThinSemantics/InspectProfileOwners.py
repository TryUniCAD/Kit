import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from math import dist,isclose
from pathlib import Path
import sys
import zipfile

p=argparse.ArgumentParser();p.add_argument('--reader-root',type=Path,required=True);p.add_argument('--evidence-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
if args.output.exists():raise ValueError('Use unused output')
sys.path.insert(0,str(args.reader_root/'src'))
from convert.adapters.solidworks.Container.Archive import KDefinitionKind,KClassRefKind
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Resolved.Configuration.ReadRectMap import ReadRectMap
from convert.adapters.solidworks.Resolved.ResolvedHead import OpenResolved
from convert.adapters.solidworks.Resolved.SystemPrefix import ReadSysPrefix
from convert.adapters.solidworks.Resolved.OriginProfile import ReadOrigin
from convert.adapters.solidworks.Resolved.ProfileEntry import ReadProfileHead
from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
from convert.adapters.solidworks.Sketch.MemberSpans import ReadMemberRows
from convert.adapters.solidworks.Sketch.Members import ReadPointMut,ReadLineItem
from convert.adapters.solidworks.Sketch.Relations import ReadDims,ReadRelations
from convert.adapters.solidworks.Sketch.Geometry import BindDimensions

here=Path(__file__).resolve().parent;pins_path=here.parent/'SolidWorksBossGeometry/ReaderPins.json';pins=json.loads(pins_path.read_text())
def verify_pins():
 for name,value in pins['files'].items():
  if sha256((args.reader_root/name).read_bytes()).hexdigest()!=value:raise ValueError('Reader source changed: '+name)
verify_pins()
truth_path=here.parent/'SolidWorksSemantics/NativeTruth.json';truth_raw=truth_path.read_bytes();scope=json.loads((here.parent/'SolidWorksSemantics/InputScope.json').read_text())
if sha256(truth_raw).hexdigest()!=scope['native_truth_sha256']:raise ValueError('Native truth differs')
results=[]
for case in json.loads(truth_raw)['cases']:
 if case['recipe']!='extrude-thin':continue
 path=args.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];raw=path.read_bytes()
 if sha256(raw).hexdigest()!=case['bundle_sha256']:raise ValueError('Bundle differs')
 with zipfile.ZipFile(path) as z:
  for file in case['archives']:
   data=z.read(file['file'])
   if sha256(data).hexdigest()!=file['sha256']:raise ValueError('Native archive differs')
   a=SldprtArchive.from_bytes(data);m=NativePartModel(a,None);op=next(v for v in m.operations if v.name=='RecipeFeature');config=op.native_stream.replace('-ResolvedFeatures','')
   cm,atom,regions=ReadRectMap(a.require(config),19000,a.get(config+'-ModelHeader'));cursor=OpenResolved(a.require(op.native_stream),cm,19 if atom else 18);system=ReadSysPrefix(cursor);origin=ReadOrigin(cursor,19000)
   start=cursor.Offset;_,_,profile=cursor.TakePointer(('moProfileFeature_c',),KDefinitionKind,CompactOnly=True);cursor.TakePointer(('moNodeName_c',),KClassRefKind,CompactOnly=True);name,fid,_=ReadProfileHead(cursor,(0x40000000,0xC0000000));sketch_offset=cursor.Offset;_,_,sketch=cursor.TakePointer(('sgSketch',),KClassRefKind,CompactOnly=True)
   local=SketchArchive(ArchiveCursor(cursor.BlobValue,cursor.Offset,cursor.NextIndex,cursor.Classes.copy(),cursor.Objects.copy()))
   points,ps=ReadMemberRows(local,local.ReadCount(),lambda:ReadPointMut(local));lines,ls=ReadMemberRows(local,local.ReadCount(),lambda:ReadLineItem(local,len(points)));ReadDims(local);relations=ReadRelations(local)
   dimensions=BindDimensions(local,points);native=case['native'][file['file']];native_profile=next(v for v in native['sketches'] if v['name']=='RecipeProfile')
   if len(lines)!=1 or len(native_profile['entities'])!=1 or len(relations)!=1 or len(dimensions)!=1:raise ValueError('Unexpected thin profile roster')
   line=lines[0];length_mm=dist(points[line[3]][2],points[line[4]][2])*1000;api_length=native_profile['entities'][0]['length_mm']
   if not isclose(length_mm,api_length,rel_tol=1e-9,abs_tol=1e-6):raise ValueError('Typed profile length differs')
   results.append({'file':file['file'],'sha256':file['sha256'],'configuration_sha256':case['configuration_sha256'],'profile_feature_id':fid,'profile_object':profile,'profile_offset':start,'sketch_offset':sketch_offset,'sketch_object':sketch,'geometry_end':local.Offset,'points':points,'lines':lines,'point_spans':[asdict(v) for v in ps],'line_spans':[asdict(v) for v in ls],'relations':[{'start':r[0],'end':r[1],'handle_object':r[2],'handle_fields':local.Handles[r[2]],'type_code':r[3],'flags':r[4]} for r in relations],'dimensions':dimensions,'dimension_spans':[asdict(v) for _,v in local.Dimensions],'native_length_mm':api_length,'typed_length_mm':length_mm,'length_agreement':True,'existing_binding_status':'refused: line native_id lookup cannot resolve handle first field','handle_slot_interpretation':'candidate requiring independent loader qualification'})
verify_pins()
report={'schema_version':1,'accepted_reader_revision':pins['accepted_source_revision'],'reader_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'native_truth_sha256':sha256(truth_raw).hexdigest(),'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'archives':len(results),'native_profile_length_agreements':len(results),'fully_decoded_features':0,'results':results}
if len(results)!=40:raise ValueError('Thin scope differs')
args.output.parent.mkdir(exist_ok=True,parents=True);args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='results'}))
