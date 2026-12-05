import argparse,dataclasses,hashlib,json
from pathlib import Path
from zipfile import ZipFile

from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.ReadGeometry import ReadGeometry
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import ReadPlacedBody
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import LinkedNodes,ResolveField,SameNodes
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems,PointCoords
from convert.adapters.Fusion.Native.Graph.OrderedFeatures import OrderedFeatures
from convert.adapters.Fusion.Native.Rectangle.ReadRectRules import ReadRectAnchor
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.adapters.Fusion.Native.Rectangle.ReadRectangle import ReadRectangle
from convert.adapters.Fusion.Native.Rectangle.OrderLines import OrderLines
from convert.adapters.Fusion.Native.Rectangle.ReadRectUnits import ReadRectUnits
from convert.adapters.Fusion.Native.DraftedRectangle.CheckDraftCache import CheckDraftCache
from convert.adapters.Fusion.Native.DraftedRectangle.ReadDraftSheets import ReadDraftSheets

ROOT=Path(__file__).resolve().parents[4]
INPUTS=ROOT/'re/CadCampaign20261204/FusionNative/Inputs'


def view(v):
 if dataclasses.is_dataclass(v):return {'type':type(v).__name__,**{f.name:view(getattr(v,f.name))for f in dataclasses.fields(v)}}
 if isinstance(v,tuple):return [view(x)for x in v]
 if isinstance(v,dict):return {k:view(x)for k,x in v.items()}
 return v


def context(graph):
 component=graph.OneClass('FusionComponent');fragment,features=OrderedFeatures(graph,component)
 if tuple(f.ClassName for f in features) not in (('DcSketch','DcExtrudeFeature','DcMoveFeature'),('DcSketch','DcExtrudeFeature','DcScaleFeature')):raise ValueError('unqualified feature sequence')
 sketchfeature,extrude,operation=features
 SameNodes(features,tuple(n for n in graph.Nodes.values()if n.SegmentId==0 and graph.HasBase(n,'DcFeature')))
 sketch=ResolveField(graph,sketchfeature,'rSketch','MSketch');plane=ResolveField(graph,sketch,'UCS','CoordinateSystem');along=ResolveField(graph,extrude,'rAlongDistance','DcDoubleParameter');taper=ResolveField(graph,extrude,'rTaperAngle','DcDoubleParameter')
 bodies=LinkedNodes(graph,extrude,'dcBodies')
 if len(bodies)!=1 or bodies[0].ClassName!='DcBody':raise ValueError('unqualified source body')
 body=ResolveField(graph,bodies[0],'rBody','Body')
 return ExtrudeContext(component,fragment,sketchfeature,sketch,plane,extrude,along,taper,body,bodies[0]),operation


def verify(path):
 raw=path.read_bytes();model=ReadDocument(raw);graph=BuildGraph(model);ctx,operation=context(graph)
 rules=LinkedNodes(graph,ctx.Sketch,'constraints');dims=LinkedNodes(graph,ctx.Sketch,'dimensions');lines=OrderLines(graph,graph.ByClass('Line3D'))
 rule,anchor,origin=ReadRectAnchor(graph,ctx,rules,lines)
 bindings=LinkedNodes(graph,ctx.SketchFeature,'dcParameters');params=tuple(ResolveField(graph,b,'parameter','Parameter')for b in bindings)
 rectangle=RectSketchProof(rules,dims,bindings,params,anchor,origin,(),ReadRectUnits(graph),PointCoords(lines[0].Fields["planeNormal"]))
 shape=ReadRectangle(graph,ctx,rectangle)
 snapshotpart=model.Snapshots[0]
 with ZipFile(path) as archive:payload=archive.read('FusionAssetName[Active]/'+snapshotpart.Name)
 snapshot=ReadGeometry(payload)
 CheckDraftCache(graph,ctx,model,snapshot)
 slots=tuple(range(len(snapshot.Entities)));table=LiveTable(0,snapshot.Entities,slots,slots,slots);solid=ReadPlacedBody(table,1)
 regions,retired=ReadDraftSheets(snapshot,table,solid,shape)
 serializer=graph.OneClass('BRepSerializer');generator=ResolveField(graph,serializer,'topEntityPIDGenerator','PassiveIdGenerator')
 scan=SeriesItems(generator.Fields['scanOrderIndex'])
 tool=ResolveField(graph,ctx.Extrude,'rExtrudeToolBody','DcExtrudeToolBody');toolcache=LinkedNodes(graph,tool,'toolbodyCaches')[0]
 profile=LinkedNodes(graph,ctx.Extrude,'profileDataRefs')[0];region=LinkedNodes(graph,profile,'dataRefs')[0];regioncache=LinkedNodes(graph,region,'caches')[0]
 return {'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(raw).hexdigest(),'operation_id':operation.ObjectId,'operation_class':operation.ClassName,'source_extrude_id':ctx.Extrude.ObjectId,'snapshot_part':snapshotpart.Name,'snapshot_sha256':hashlib.sha256(payload).hexdigest(),'snapshot_header':view(snapshot.Header),'snapshot_entities':len(snapshot.Entities),'passive_generator_id':generator.ObjectId,'scan_order':list(scan),'tool_cache_id':toolcache.ObjectId,'tool_passive_id':toolcache.Fields['cachedEntityId'],'region_cache_id':regioncache.ObjectId,'region_passive_id':regioncache.Fields['cachedEntityId'],'current_sketch_passive_id':ctx.Sketch.Fields['bodyId'],'retired_passive_ids':list(scan[3:]),'current_solid_bounds_cm':[[min(a),max(a)]for a in zip(*solid.PointsCm)],'current_region_count':len(regions),'retired_entity_count':len(retired),'all_snapshot_records_accounted':True,'meaning':'snapshot solid belongs to selected source-extrude tool cache; current profile/sketch sheets and optional retired sketch sheet selected by passive generator owner order; not the final modifying-operation body'}


def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 if args.output.exists():p.error('output must be unused')
 rows=[]
 for name in ('MoveBodyBaseline.f3d','MoveBodyEditDxMm.f3d','ScaleBodyBaseline.f3d','ScaleBodyEditScaleFactor.f3d'):
  rows.append(verify(INPUTS/name))
 report={'schema':1,'results':rows,'reused_unchanged_checks':['CheckDraftCache','ReadDraftSheets','DraftSheetSlots','CheckOldSheet'],'native_calls':0,'strict_qualified':False}
 args.output.parent.mkdir(exist_ok=True,parents=True);args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({'cases':len(rows),'all_snapshot_records_accounted':True,'strict_qualified':False}))


if __name__=='__main__':main()
