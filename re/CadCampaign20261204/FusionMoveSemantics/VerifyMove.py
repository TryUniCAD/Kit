import argparse
import dataclasses
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from convert.Formats.Fusion.Moves.MoveAsmHistory import ReadMoveHist, ReadMovePrior
from convert.Formats.Fusion.Moves.MoveAsmNames import ReadMoveNames
from convert.Formats.Fusion.Topology.AsmEdge.AsmPrism import ReadAsmPrism
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.Moves.MoveRecords import ReadMoveRecords
from interchange.Features.FeatureBoundMove import BoundMove
from interchange.Features.MoveValues import GetMoveValues
from tests.Convert.FusionRead import OpenResearch
from tests.Convert.Api.Fusion.MoveNative.MoveArchive import KMoveCases, KMoveRoot
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent


def digest(value):return hashlib.sha256(value).hexdigest()


def write(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def axis_record(doc,param):
    p={v.id:v for v in doc.parameters}; e=param.expression
    if e is None:raise ValueError('move has no axis expression')
    return {'name':param.name,'expression':e.source,'value_internal':param.value.value,'unit':param.attributes['fusion.display_unit'],'dependencies':[p[i].name for i in e.parameter_ids]}


def compare(actual,expected,path='',result=None):
    if result is None:result=[]
    if isinstance(expected,dict):
        if actual.keys()!=expected.keys():raise ValueError('comparison field inventory differs '+path)
        for k,v in expected.items():compare(actual[k],v,path+'/'+k,result)
    elif isinstance(expected,list):
        if len(actual)!=len(expected):raise ValueError('comparison sequence differs '+path)
        for i,v in enumerate(expected):compare(actual[i],v,path+'/'+str(i),result)
    else:
        if actual!=expected:raise ValueError(f'native mismatch {path}: {actual!r}!={expected!r}')
        result.append({'field':path,'decoded':actual,'native':expected})
    return result


def verify(row,truth,out):
    name,checksum,distance,start,end=row;path=KMoveRoot/name;raw=path.read_bytes()
    if digest(raw)!=checksum:raise ValueError('move input changed')
    doc=OpenResearch(path,StrictMode=False);feature=doc.feature_timeline[-1];definition=feature.definition
    if not isinstance(definition,BoundMove):raise ValueError('missing actual BoundMove')
    params={v.id:v for v in doc.parameters};picks={v.id:v for v in doc.selections}
    shift=GetMoveValues(feature,definition,params,picks);body=doc.bodies[0];bounds=body.topology.bounding_box
    if bounds is None or shift.x!=distance or shift.y!=0 or shift.z!=0:raise ValueError('move translation disagrees')
    axes=[axis_record(doc,params[i])for i in definition.TranslationParameterIds]
    actual={'body_count':len(doc.bodies),'volume_mm3':body.topology.volume,'surface_area_mm2':body.topology.surface_area,'body':{'name':body.name,'bounding_box_mm':[[bounds.minimum.x,bounds.minimum.y,bounds.minimum.z],[bounds.maximum.x,bounds.maximum.y,bounds.maximum.z]],'faces':body.topology.face_count,'edges':body.topology.edge_count,'vertices':body.topology.vertex_count},'recipe_definition':{'type':'MoveFeature','parametric':True,'definition_type':'MoveFeatureTranslateXYZDefinition','design_space':definition.CoordinateSpace=='design','parameters':{'dx_mm':axes[0]},'y_distance':axes[1],'z_distance':axes[2],'input_entities':[{'name':picks[definition.BodySelectionIds[0]].name,'type':'BRepBody'}]}}
    comparisons=[]
    for observed in truth:
        expected={k:observed[k]for k in ('body_count','volume_mm3','surface_area_mm2','recipe_definition')}
        expected['body']={k:observed['bodies'][0][k]for k in ('name','bounding_box_mm','faces','edges','vertices')}
        comparisons.extend(compare(actual,expected))
    native=ReadMoveRecords(ReadDocument(raw));record=native[304]
    with ZipFile(path) as a:
        member=next(n for n in a.namelist()if n.endswith('.smbh'));blob=a.read(member)
    history=ReadMoveHist(blob,start,end);prior=ReadMovePrior(history,1);final,evidence=ReadMoveNames(history.Initial)
    before=ReadAsmPrism(prior,1,4,AllowIdentity=True);after=ReadAsmPrism(final,1,4,AllowIdentity=True)
    if before.Names.keys()!=after.Names.keys():raise ValueError('source face names changed')
    text=doc.to_json();restored=type(doc).from_json(text)
    if restored!=doc:raise ValueError('complete sdk document roundtrip differs')
    (out/(path.stem+'.Document.json')).write_text(text+'\n')
    return {'path':str(path.relative_to(ROOT)),'sha256':checksum,'live_translation_mm':[shift.x,shift.y,shift.z],'axis_parameters':axes,'native_feature_id':304,'native_start_end':[record.Fields['startModelHS'],record.Fields['endModelHS']],'selected_source':dict(picks[definition.BodySelectionIds[0]].query),'native_comparison_count':len(comparisons),'native_comparisons':comparisons,'asm':{'member':member,'sha256':digest(blob),'int_width':4,'prior_records':len(prior.Records),'final_records':len(final.Records),'same_six_source_names':True,'source_face_names':list(before.Names),'nested_name_records':len(evidence),'nested_component_domain':'transform-stage generic-name component, not a feature object identity','nested_components':sorted({v[3][15][1]for v in evidence})},'document_json_sha256':digest(text.encode()),'document_roundtrip':True,'diagnostics':[{'code':v.code,'message':v.message}for v in doc.diagnostics],'qualification':'unqualified; no writer, strict native projection, broader move modes or held-out generalization acceptance'}


def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--native-report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    if args.output.exists():p.error('output must be unused')
    raw=args.native_report.read_bytes();report=json.loads(raw);case=next(c for c in report['cases']if c['case']['recipe']=='move-body')
    if report['status']!='complete' or case['archive']['sha256']!=KMoveCases[0][1] or case['edits'][0]['archive']['sha256']!=KMoveCases[1][1]:raise ValueError('native source acceptance differs')
    truths=[[case['reopened']['observed'],case['rebuilt']['observed']],[case['edits'][0]['changed']['observed']]]
    args.output.mkdir(parents=True)
    result=[verify(row,truth,args.output)for row,truth in zip(KMoveCases,truths,strict=True)]
    native={'report_sha256':digest(raw),'source_revision':report['source_revision'],'application_build':report['application_build'],'status':report['status'],'healthy_control_before':report['healthy_control_before'],'healthy_control_after':report['healthy_control_after'],'archive_baseline':case['archive'],'archive_edit':case['edits'][0]['archive'],'observations':truths}
    for observations in native['observations']:
        for observed in observations:
            observed.pop('authoring_calls',None)
    write(args.output/'NativeTruth.json',native)
    pins={str(Path(m.__file__).resolve().relative_to(ROOT)):digest(Path(m.__file__).read_bytes())for m in list(sys.modules.values())if getattr(m,'__file__',None)and Path(m.__file__).resolve().is_relative_to(ROOT/'src')and Path(m.__file__).is_file()}
    write(args.output/'SourcePins.json',{'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'files':pins})
    write(args.output/'SemanticReport.json',{'schema':1,'inputs':2,'native_comparisons':sum(v['native_comparison_count']for v in result),'results':result,'unchanged_generic_prism_checks':True,'native_calls_performed':0,'completed_features':0})
    print(json.dumps({'inputs':2,'native_comparisons':sum(v['native_comparison_count']for v in result),'fully_qualified_features':0}))


if __name__=='__main__':main()
