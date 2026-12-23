import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from convert.Formats.Fusion.DocumentRead import ReadFusionDoc
from convert.Formats.Fusion.ArchiveRead.IndexedArchive import OpenFusionZip
from convert.Formats.Fusion.ZipHistory import ReadBulkHistory
from convert.Formats.Fusion.BodyInputs.InputContext import ReadInputScope
from convert.Formats.Fusion.BodyInputs.ScaleControls import ReadScaleData
from convert.Formats.Fusion.SelectionProxy import KSelectProxy, SelectCursor
from interchange.Features.FeatureBoundScale import BoundScale
from interchange.Features.BoundScaleValues import GetScaleValues

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_pins():
    paths = {ROOT / 'src/convert/Formats/Fusion/DocumentRead.py'}
    for folder in ('src/convert/Formats/Fusion/Scales', 'src/convert/Formats/Fusion/BodyInputs'):
        paths.update((ROOT / folder).glob('*.py'))
    paths.add(Path(__file__).resolve())
    paths.add(HERE / 'NativeTruth.json')
    return [{'path':p.relative_to(ROOT).as_posix(),'sha256':digest(p)} for p in sorted(paths)]


def decode(case):
    path = ROOT / case['path']
    if digest(path) != case['sha256'] or path.stat().st_size != case['size_bytes']:
        raise ValueError('native input differs from its measured archive')
    data = path.read_bytes()
    document = ReadFusionDoc(data)
    if document != ReadFusionDoc(data):
        raise ValueError('repeated semantic decoding differs')
    feature = document.feature_timeline[-1]
    definition = feature.definition
    if not isinstance(definition, BoundScale):
        raise ValueError('terminal feature has no qualified bound scale')
    parameters = {v.id:v for v in document.parameters}
    selections = {v.id:v for v in document.selections}
    factors, center = GetScaleValues(feature, definition, parameters, selections)
    observed = case['native_readback']
    checks = []
    def check(field, actual, expected):
        checks.append({'field':field,'actual':actual,'expected':expected,'passed':actual==expected})
        if actual != expected:
            raise ValueError('native semantic comparison differs: '+field)
    expected_feature = observed['feature_tree'][-1]
    check('scale.name',feature.name,expected_feature['name'])
    check('scale.order',feature.order,expected_feature['index'])
    check('scale.kind',feature.kind.value,'scale')
    check('scale.uniform',len(definition.FactorParameterIds)==1,observed['recipe_definition']['uniform'])
    expected_factor = observed['recipe_definition']['parameters']['scale_factor']['value_internal']
    for axis, value in zip('xyz',(factors.x,factors.y,factors.z)):
        check('scale.factor.'+axis,value,expected_factor)
    for axis, value, expected in zip('xyz',(center.x,center.y,center.z),observed['recipe_definition']['point_mm']):
        check('scale.center_mm.'+axis,value,expected)
    by_name = {v.name:v for v in document.parameters}
    check('parameters.names',sorted(by_name),sorted(v['name'] for v in observed['parameters']))
    for truth in observed['parameters']:
        value = by_name[truth['name']]
        prefix = 'parameter.'+value.name+'.'
        check(prefix+'value_internal',value.value.value,truth['value_internal'])
        check(prefix+'expression',value.expression.source,truth['expression'])
        check(prefix+'display_unit',value.attributes['fusion.display_unit'],truth['unit'])
        native_role = value.attributes['fusion.native_role']
        check(prefix+'role',None if native_role=='User Parameter' else native_role,truth['role'])
        check(prefix+'dependencies',[parameters[p].name for p in value.expression.parameter_ids],truth['dependencies'])
    driver = parameters[definition.FactorParameterIds[0]]
    check('scale.factor.owner',driver.owner_id,feature.id)
    check('scale.factor.expression',driver.expression.source,observed['recipe_definition']['parameters']['scale_factor']['expression'])
    check('scale.factor.dependencies',[parameters[p].name for p in driver.expression.parameter_ids],observed['recipe_definition']['parameters']['scale_factor']['dependencies'])
    check('scale.center.kind',selections[definition.CenterSelectionId].query['kind'],'component_origin_point')
    source = selections[definition.BodySelectionIds[0]].query['source_feature_id']
    check('scale.source_feature.name',next(v.name for v in document.feature_timeline if v.id==source),observed['feature_tree'][-2]['name'])
    check('scale.source_body_count',len(definition.BodySelectionIds),len(observed['recipe_definition']['input_entities']))
    check('body.count',len(document.bodies),observed['body_count'])
    if document.brep is None:
        raise ValueError('scale has no reconstructed cache verified boundary model')
    for index,(body,truth) in enumerate(zip(document.bodies,observed['bodies'],strict=True)):
        prefix = f'body.{index}.'
        check(prefix+'name',body.name,truth['name'])
        check(prefix+'solid',body.topology.solid_count==1,truth['solid'])
        check(prefix+'volume_mm3',body.topology.volume,truth['volume_mm3'])
        check(prefix+'surface_area_mm2',body.topology.surface_area,observed['surface_area_mm2'])
        for field,native in [('face_count','faces'),('edge_count','edges'),('vertex_count','vertices')]:
            check(prefix+field,getattr(body.topology,field),truth[native])
        bounds = body.topology.bounding_box
        check(prefix+'bounds_mm',[[bounds.minimum.x,bounds.minimum.y,bounds.minimum.z],[bounds.maximum.x,bounds.maximum.y,bounds.maximum.z]],truth['bounding_box_mm'])
        check(prefix+'final_feature_id',body.final_feature_id,feature.id)
    with OpenFusionZip(data,None) as archive:
        bulk,spans = archive.ReadDesign()
        histories,_,_ = ReadBulkHistory(bulk,spans)
        context = ReadInputScope(bulk,spans,histories[0],document.feature_timeline)
        fields = ReadScaleData(bulk,context.Owners,int(feature.provenance.native_id))
        cursor = SelectCursor(bulk,context.Owners,fields.ProxyId,KSelectProxy)
        wire = {'scale_feature_id':int(feature.provenance.native_id),'cached_uniform_factor':fields.CachedFactor,'factor_binding_ids':fields.FactorIds,'center_backend_id':fields.CenterId,'input_proxy_id':fields.ProxyId,'repeated_proxy_markers':[cursor.DataValue[-53:-49].hex(),cursor.DataValue[-41:-37].hex()]}
    encoded = json.loads(document.to_json())
    semantic = {key:encoded[key] for key in ('feature_timeline','parameters','selections','bodies','brep','diagnostics')}
    return {'schema_version':1,'input':case['path'],'sha256':case['sha256'],'status':'scale_stage_verified_partial_document','deterministic':True,'wire':wire,'semantic':semantic,'native_comparisons':checks,'fully_decoded_features':0,'remaining':['strict typed graph scale class and complete document projection','complete source sketch design intent qualification','materials appearance assembly and other native domains','same family reserved holdout qualification','generated output and native target conversion acceptance']}


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():
        parser.error('output must be unused')
    before=source_pins()
    truth=json.loads((HERE/'NativeTruth.json').read_text())
    results=[decode(case) for case in truth['cases']]
    if source_pins()!=before:
        raise ValueError('decoder source changed during replay')
    args.output.mkdir(parents=True)
    strict=[]
    for result in results:
        name=Path(result['input']).stem
        (args.output/(name+'.json')).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        destination=args.output/(name+'Strict.json')
        command=[sys.executable,'-m','KitCli','decode',result['input'],'--from','fusion.f3d','--output',str(destination)]
        reply=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=60,check=False)
        if reply.returncode==0 or destination.exists():
            raise ValueError('strict boundary unexpectedly admitted the unqualified document')
        strict.append({'input':result['input'],'exit_code':reply.returncode,'stdout':reply.stdout,'stderr':reply.stderr,'output_created':destination.exists(),'partial_requested':False})
    if source_pins()!=before:
        raise ValueError('decoder source changed during strict probes')
    report={'schema_version':1,'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'source_state':'working tree pins authoritative','source_pins':before,'native_report':truth['native_report'],'cases':len(results),'native_semantic_comparisons':sum(len(v['native_comparisons'])for v in results),'all_comparisons_passed':True,'all_repeat_decodes_deterministic':True,'strict':strict,'fully_decoded_features':0,'status':'scale_stage_verified_partial_document','outputs':[{'path':p.name,'sha256':digest(p)}for p in sorted(args.output.glob('*.json'))]}
    (args.output/'Report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key]for key in ('cases','native_semantic_comparisons','status','fully_decoded_features')}))


if __name__=='__main__':
    main()
