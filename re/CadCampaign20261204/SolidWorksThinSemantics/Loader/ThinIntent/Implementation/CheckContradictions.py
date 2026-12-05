import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import zipfile

P=argparse.ArgumentParser();P.add_argument('--reader-root',type=Path,required=True);P.add_argument('--evidence-root',type=Path,required=True);P.add_argument('--output',type=Path,required=True);A=P.parse_args();HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(A.reader_root/'src'),str(HERE.parent.parent)]
from convert.api import open_document
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Thin.ReadThinSource import ReadThinSource
from convert.adapters.solidworks.Core.Thin.ReadThinBody import ReadThinBody
from convert.adapters.solidworks.Core.Thin.ReadWallOwner import ReadWallOwner
from convert.adapters.solidworks.Core.Thin.ReadThinRules import ReadThinRules
from convert.adapters.solidworks.Core.Thin.ReadThinOrigin import ReadThinOrigin
from convert.adapters.solidworks.Core.Thin.ThinParams import MakeThinParams
from convert.adapters.solidworks.Core.Thin.BindThinBody import BindThinBody
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadMgrAtom import ReadMgrAtom
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.freecad.Adapter import IsExtrusion,CheckFeatures
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from dataclasses import replace
from io import BytesIO
from interchange.Core.Common import FreezeMapping
from interchange.Features.FeatureThinExt import ThinExtrude
from ThinClosureMetrics import graph_digest


def main():
 if A.output.exists():raise ValueError('Use unused output')
 pins=json.loads((HERE/'ReaderPins.json').read_text());before={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files']:raise ValueError('Pinned source differs')
 truth_path=HERE.parent.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';rawtruth=truth_path.read_bytes()
 if sha256(rawtruth).hexdigest()!='237fbc4e1e10b0912c81e8546eb4a8f438efa61c0d1af1e18542fcdd21049bde':raise ValueError('Native truth differs')
 case=next(v for v in json.loads(rawtruth)['cases'] if v['recipe']=='extrude-thin');path=A.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];bundle=path.read_bytes()
 if sha256(bundle).hexdigest()!=case['bundle_sha256']:raise ValueError('Original bundle differs')
 with zipfile.ZipFile(path) as z:data=z.read(case['archives'][0]['file'])
 if sha256(data).hexdigest()!=case['archives'][0]['sha256']:raise ValueError('Original archive differs')
 archive=SldprtArchive.from_bytes(data);source=ReadThinSource(archive,0);original_digest=graph_digest(source.LinkValue);doc=open_document(data,source_format='solidworks.sldprt',include_brep=True,include_tessellation=False,strict=False);step=next(v for v in doc.feature_timeline if isinstance(v.definition,ThinExtrude));sketch=next(v for v in doc.sketches if v.id==step.sketch_id);atom=ReadMgrAtom(source.LinkValue);line=source.LineValue;dims=line.SketchValue.FieldsValue['dims'];points=NativeRows(line.SketchValue.FieldsValue['points']);origin_unit=line.OriginComponent.FieldsValue['f58'];results=[]
 cases=[('configured_atom_producer',atom.FieldsValue,'f12c',999,'body'),('body_match',atom.FieldsValue,'f180',atom.FieldsValue['f180']+1,'body'),('wall_role',source.SecondWall.DimensionValue.FieldsValue,'f68',1,'wall'),('negative_second_wall',source.SecondWall.ParameterValue.FieldsValue,'f58',-1.0,'wall'),('first_wall_owner_alias',source.FirstWall.DimensionValue.FieldsValue,'f28',source.DepthValue.Parameter,'first'),('axis_raw_roster_selector',line.AxisValue['h1'].FieldsValue,'idx',1,'axis'),('origin_part_owner',origin_unit.FieldsValue,'owner',source.ProfileValue,'origin'),('coincidence_operands',line.Coincidence['h1'].FieldsValue,'idx',0,'origin'),('live_depth_disagrees_saved_body',source.DepthValue.Parameter.FieldsValue,'f58',source.DepthValue.Parameter.FieldsValue['f58']*1.2,'geometry')]
 for name,fields,key,replacement,kind in cases:
  old=fields[key];fields[key]=replacement
  try:
   try:
    if kind=='body':ReadThinBody(archive,source)
    elif kind=='wall':ReadWallOwner(source.SecondWall.DisplayValue,'f868.f10')
    elif kind=='first':ReadWallOwner(source.FirstWall.DisplayValue,'f868.f08')
    elif kind=='axis':ReadThinRules(line.SketchValue,line.EndpointSlots,line.GeometryValue)
    elif kind=='origin':ReadThinOrigin(source.LinkValue,points,line.Coincidence,line.EndpointSlots[0])
    else:BindThinBody(archive,source,step,step.definition,MakeThinParams(source),sketch,{v.id:v for v in doc.support_planes},doc.bodies[0],True)
   except (ValueError,TypeError) as e:results.append({'case':name,'refused':True,'exception_type':type(e).__name__,'message':str(e)})
   else:raise ValueError('Contradiction was accepted: '+name)
  finally:fields[key]=old
  if graph_digest(source.LinkValue)!=original_digest:raise ValueError('Disposable graph did not restore exactly')
 stripped=replace(doc,metadata=FreezeMapping(),diagnostics=(),source=replace(doc.source,attributes=FreezeMapping()))
 if SldprtWriter().supports(stripped,BytesIO()) or IsExtrusion(step):raise ValueError('Stripped metadata admitted thin definition as ordinary native extrusion')
 try:CheckFeatures(stripped)
 except ValueError as e:writer={'freecad_feature_gate_refused':True,'message_sha256':sha256(str(e).encode()).hexdigest()}
 else:raise ValueError('FreeCAD feature gate admitted thin model')
 if before!={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']} or sha256(path.read_bytes()).hexdigest()!=case['bundle_sha256'] or graph_digest(source.LinkValue)!=original_digest:raise ValueError('Original source or corpus changed')
 out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins_sha256':sha256((HERE/'ReaderPins.json').read_bytes()).hexdigest(),'original_archive_sha256':sha256(data).hexdigest(),'original_resolved_graph_digest':original_digest,'decoded_graph_contradictions_refused':len(results),'original_native_bytes_modified':False,'original_graph_restored_after_each_case':True,'solidworks_writer_support_refused_stripped_metadata':True,'ordinary_freecad_extrusion_type_refused':True,**writer,'writer_outputs':0,'native_calls':0,'results':results};A.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'}))


if __name__=='__main__':main()
