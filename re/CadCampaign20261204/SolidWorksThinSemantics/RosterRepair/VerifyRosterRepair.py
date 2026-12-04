import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

BOOT=argparse.ArgumentParser(add_help=False);BOOT.add_argument('--reader-root',type=Path,required=True);ARGS,_=BOOT.parse_known_args();ROOT=ARGS.reader_root
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'re/automation'),str(HERE.parent)]
from InspectThin import inspect,same


def inspect_roster(job):
 from convert.adapters.solidworks.Container.Archive import ArchiveError,KDefinitionKind,KClassRefKind
 from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
 from convert.adapters.solidworks.Container.Container import SldprtArchive
 from convert.adapters.solidworks.Core.Adapter import NativePartModel
 from convert.adapters.solidworks.Resolved.Configuration.ReadRectMap import ReadRectMap
 from convert.adapters.solidworks.Resolved.ResolvedHead import OpenResolved
 from convert.adapters.solidworks.Resolved.SystemPrefix import ReadSysPrefix
 from convert.adapters.solidworks.Resolved.OriginProfile import ReadOrigin
 from convert.adapters.solidworks.Resolved.ProfileEntry import ReadProfileHead
 from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
 from convert.adapters.solidworks.Sketch.Geometry import ReadGeoSpansMut
 from convert.adapters.solidworks.Sketch.InlineSketch import CheckInline
 from convert.adapters.solidworks.Sketch.SketchTail import ReadSketchTail
 a=SldprtArchive.from_bytes(job['content']);m=NativePartModel(a,None);op=next(v for v in m.operations if v.name=='RecipeFeature');config=op.native_stream.replace('-ResolvedFeatures','')
 cm,atom,_=ReadRectMap(a.require(config),19000,a.get(config+'-ModelHeader'));cursor=OpenResolved(a.require(op.native_stream),cm,19 if atom else 18);ReadSysPrefix(cursor);ReadOrigin(cursor,19000)
 _,_,profile=cursor.TakePointer(('moProfileFeature_c',),KDefinitionKind,CompactOnly=True);cursor.TakePointer(('moNodeName_c',),KClassRefKind,CompactOnly=True);name,fid,_=ReadProfileHead(cursor,(0x40000000,0xC0000000));sketch_offset=cursor.Offset;_,_,sketch=cursor.TakePointer(('sgSketch',),KClassRefKind,CompactOnly=True);CheckInline(cursor,sketch_offset,sketch)
 local=SketchArchive(ArchiveCursor(cursor.BlobValue,cursor.Offset,cursor.NextIndex,cursor.Classes.copy(),cursor.Objects.copy()));geometry,members=ReadGeoSpansMut(local,sketch)
 if len(geometry['lines'])!=1 or len(geometry['member_relations'])!=1:raise ValueError('Thin line roster differs')
 relation=geometry['member_relations'][0];slot=relation['line_handle_fields'][0];line=geometry['lines'][slot]
 native_profile=next(v for v in job['native']['sketches'] if v['name']=='RecipeProfile');axes=[v for v in native_profile['relations'] if v['type'] in (4,5)]
 if len(axes)!=1 or relation['type_code']!=axes[0]['type'] or relation['segment_native_id']!=line['native_id'] or slot!=0 or line['native_id']!=1 or line['member_index']!=1:raise ValueError('Actual native row/identity binding differs')
 full_profile_status='accepted';remaining=None
 try:ReadSketchTail(local,geometry)
 except ArchiveError as e:full_profile_status='refused';remaining={'error_type':type(e).__name__,'reason':str(e),'cursor_offset':local.Offset}
 full=inspect(job)
 return full|{'typed_roster':{'profile_object':profile,'profile_feature_id':fid,'sketch_object':sketch,'sketch_offset':sketch_offset,'selected_raw_slot':slot,'selected_member_index':line['member_index'],'selected_native_id':line['native_id'],'relation':relation,'geometry_end':geometry['geometry_end'],'native_axis_type':axes[0]['type'],'binding_agreement':True,'full_profile_status':full_profile_status,'remaining_refusal':remaining}}


def main():
 p=argparse.ArgumentParser(parents=[BOOT]);p.add_argument('--evidence-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--workers',type=int,default=4);args=p.parse_args()
 if args.output.exists() or not 1<=args.workers<=4:raise ValueError('Use unused output and bounded workers')
 pins_path=HERE/'ReaderPins.json';pins=json.loads(pins_path.read_text())
 for name,value in pins['files'].items():
  if sha256((ROOT/name).read_bytes()).hexdigest()!=value:raise ValueError('Reader source differs: '+name)
 truth_path=HERE.parent.parent/'SolidWorksSemantics/NativeTruth.json';raw=truth_path.read_bytes();scope=json.loads((HERE.parent/'InputScope.json').read_text())
 if sha256(raw).hexdigest()!=scope['native_truth_sha256']:raise ValueError('Native truth differs')
 baseline_path=HERE.parent/'Evidence/Baseline.json';baseline=json.loads(baseline_path.read_text());selected={(v['configuration_sha256'],v['file']):v for v in baseline['results']};jobs=[]
 for case in json.loads(raw)['cases']:
  if case['recipe']!='extrude-thin':continue
  before,after=(case['controls'][k] for k in ('healthy_control_before','healthy_control_after'))
  if before['native_sha256']!=after['native_sha256'] or before['body_count']<=0 or not same(before['volume_mm3'],after['volume_mm3']) or not same(before['center_of_mass_mm'],after['center_of_mass_mm']):raise ValueError('Native controls differ')
  path=args.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];content=path.read_bytes()
  if sha256(content).hexdigest()!=case['bundle_sha256']:raise ValueError('Native bundle differs')
  with zipfile.ZipFile(path) as z:
   for file in case['archives']:
    original=selected[(case['configuration_sha256'],file['file'])];data=z.read(file['file'])
    if sha256(data).hexdigest()!=original['sha256']:raise ValueError('Native archive differs')
    jobs.append({k:original[k] for k in ('file','sha256','configuration_sha256','bundle_sha256')}|{'content':data,'native':case['native'][file['file']]})
 if len(jobs)!=40:raise ValueError('Thin scope differs')
 with ProcessPoolExecutor(max_workers=args.workers,mp_context=get_context('spawn')) as executor:results=list(executor.map(inspect_roster,jobs,chunksize=1))
 for name,value in pins['files'].items():
  if sha256((ROOT/name).read_bytes()).hexdigest()!=value:raise ValueError('Reader source changed: '+name)
 report={'schema_version':1,'accepted_base_revision':pins['accepted_base_revision'],'overlay_files':pins['overlay_files'],'reader_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'reused_full_inspector_sha256':sha256((HERE.parent/'InspectThin.py').read_bytes()).hexdigest(),'native_truth_sha256':sha256(raw).hexdigest(),'baseline_report_sha256':sha256(baseline_path.read_bytes()).hexdigest(),'archives':len(results),'native_scalar_and_geometry_agreements':sum(c['agreement'] for v in results for c in v['checks']),'mismatches':sum(not c['agreement'] for v in results for c in v['checks']),'native_axis_roster_binding_agreements':sum(v['typed_roster']['binding_agreement'] for v in results),'full_profile_refusals_retained':sum(v['typed_roster']['full_profile_status']=='refused' for v in results),'fully_decoded_features':0,'native_output_acceptance':'not_established','results':results}
 args.output.mkdir(parents=True);(args.output/'Report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='results'}))


if __name__=='__main__':main()
