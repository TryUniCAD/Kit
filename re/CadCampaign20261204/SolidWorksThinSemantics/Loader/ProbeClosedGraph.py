import argparse
from dataclasses import replace
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys
import zipfile

p=argparse.ArgumentParser();p.add_argument('--reader-root',type=Path,required=True);p.add_argument('--evidence-root',type=Path,required=True);p.add_argument('--case-index',type=int,default=0);p.add_argument('--file-index',type=int,default=0);args=p.parse_args();sys.path.insert(0,str(args.reader_root/'src'))
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Resolved.MakeResolvedCtx import MakeResolvedCtx
from convert.adapters.solidworks.Archive.Resolved.ReadMbsMut import ReadMbsMut
from convert.adapters.solidworks.Archive.Resolved.FindModelRoot import FindModelRoot
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField as F
from convert.adapters.solidworks.Archive.Bodies.ReadBodyMut import ReadBodyMut
from convert.adapters.solidworks.Archive.Bodies.BodyReport import GetBodyReport
from convert.adapters.solidworks.Archive.Bodies.NormalizeCount import NormalizeCount
from convert.adapters.solidworks.Archive.Counts.ReadCount import ReadCount
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Reading.ReadGraphNode import ReadNodeMut
from convert.adapters.solidworks.Archive.Maps.ArchiveMaps import ArchiveMaps

here=Path(__file__).resolve().parent;truth=json.loads((here.parent.parent/'SolidWorksSemantics/NativeTruth.json').read_text());case=[v for v in truth['cases'] if v['recipe']=='extrude-thin'][args.case_index];file=case['archives'][args.file_index];path=args.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];raw=path.read_bytes()
assert sha256(raw).hexdigest()==case['bundle_sha256'];data=zipfile.ZipFile(path).read(file['file']);assert sha256(data).hexdigest()==file['sha256'];archive=SldprtArchive.from_bytes(data)
header=ReadHeaderGraph(archive.require('Contents/Config-0-ModelHeader'),19000);cfg=ReadConfigMut(archive.require('Contents/Config-0'),19000,header);cmgr=ReadCmgrMut(archive.require('Contents/CMgr'),19000)
for v in (cfg,cmgr):assert v.ReportValue['completed'] and not v.ReportValue['missing_schemas'] and not v.ReportValue['provisional_schemas']
ctx=MakeResolvedCtx(19000,cfg.MapValue,MakeLinkContext(cfg,cmgr),None,ReadSource=True)
ctx.LayoutsValue=dict(ctx.LayoutsValue)|{
'moThinSpec_c':(F('Node','f08'),F('Node','f10'),F('Scalar','f2c','i32'),F('Scalar','f30','f64'),F('Scalar','f38','f64'),F('Scalar','f28','i32'),F('Scalar','f40','i32'),F('Node','f48'),F('Scalar','f50','i32'),F('Scalar','f54','i32')),
'moExtruThin_c':(F('Base','moExtrusion_c'),F('Node','f868','moThinSpec_c'),F('Array','f860','u16',BodyValue=(F('Scalar','f00','u32'),F('Scalar','f04','u32'),F('Scalar','f08','u32')),CountValue='n860')),
'moThinOffsetSurfIdRep_c':ctx.LayoutsValue['moSimpleSurfIdRep_c'],
'moThinClosingSurfIdRep_c':ctx.LayoutsValue['moEndFaceSurfIdRep_c']}
ctx.LayoutsValue['sk.sgSketch.FUN_4c5a0f00']=tuple(replace(rule,BodyValue=(F('Node','d','sgValG2Dim'),)) if rule.NameValue=='val_g2' else rule for rule in ctx.LayoutsValue['sk.sgSketch.FUN_4c5a0f00'])
ctx.LayoutsValue['sgPntPntDist']=(F('Base','sk.sgDim.FUN_4c5868d0'),F('Scalar','fa0','u16'),F('Branch','fa0',BodyValue=(F('Fail','unsupported distance transform'),),ModeValue='NotEquals'),F('Node','h1','sgPointHandle'),F('Node','h2','sgPointHandle'),F('Scalar','f180','u16'),F('Scalar','f184','u16'),F('Scalar','f1b8','u16'),F('Scalar','f1bc','u16'),F('Node','plane','sg3DPlaneHandle'),F('Embed','dir','mgVector_c.restore'))
ctx.LayoutsValue['ThreeDRadiusDim_c']=ctx.LayoutsValue['ParallelPlaneDistanceDim_c']
ctx.LayoutsValue['moSkDimHandleValG2_c']=ctx.LayoutsValue['moSkDimHandleRadial_c']
ctx.SchemasValue=dict(ctx.SchemasValue)|{name:(1,) for name in ('moThinSpec_c','moExtruThin_c','moThinOffsetSurfIdRep_c','moThinClosingSurfIdRep_c','sgPntPntDist','moSkDimHandleValG2_c','ThreeDRadiusDim_c')}
ctx.VirtualValue=dict(ctx.VirtualValue)|{('moExtruThin_c',slot):ctx.VirtualValue[('moExtrusion_c',slot)] for slot in (1000,1016,1208,1216)}
cursor=BinaryReader(archive.require('Contents/Config-0-ResolvedFeatures'));base=cursor.ReadUnsigned(4);assert base==cfg.MapValue.CounterValue;count,cursor.OffsetValue=ReadCount(cursor.BytesValue,cursor.OffsetValue);count=NormalizeCount(count,'');reader=GraphReader(cursor,ArchiveMaps(base,cfg.MapValue),partial(ReadBodyMut,ctx))
try:
 roots=tuple(ReadNodeMut(reader) for _ in range(count));fields=ReadMbsMut(ctx,reader,FindModelRoot(cfg.MapValue));assert not cursor.GetRemaining();ctx.UsageValue.IsComplete=True
 print(json.dumps({'complete':True,'roots':len(roots),'offset':cursor.OffsetValue,'next_map':reader.MapValue.Snapshot().CounterValue,'report':{k:v for k,v in GetBodyReport(ctx.UsageValue).items() if k not in ('used_schemas','schema_calls','field_calls')}},default=str))
 for e in reader.MapValue.Snapshot().EntriesValue:
  n=e.EntryValue
  if getattr(getattr(n,'ClassValue',None),'NameValue',None)=='moThinSpec_c':print('THIN',json.dumps({k:({'class':v.ClassValue.NameValue} if hasattr(v,'ClassValue') else v) for k,v in n.FieldsValue.items()},default=str))
except Exception as e:
 print(json.dumps({'complete':False,'error':str(e),'error_type':type(e).__name__,'offset':cursor.OffsetValue,'report':{k:v for k,v in GetBodyReport(ctx.UsageValue).items() if k not in ('used_schemas','schema_calls','field_calls')}},default=str))
 for e in reader.MapValue.Snapshot().EntriesValue:
  n=e.EntryValue
  if getattr(getattr(n,'ClassValue',None),'NameValue',None)=='moThinSpec_c':print('PARTIAL_THIN',json.dumps({k:({'class':v.ClassValue.NameValue} if hasattr(v,'ClassValue') else v) for k,v in n.FieldsValue.items()},default=str))
 raise
