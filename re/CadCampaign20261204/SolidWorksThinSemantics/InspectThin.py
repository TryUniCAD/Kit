import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from hashlib import sha256
import json
from math import isclose
from multiprocessing import get_context
from pathlib import Path
import struct
import sys
import zipfile


HERE = Path(__file__).resolve().parent
BOOT = argparse.ArgumentParser(add_help=False)
BOOT.add_argument('--reader-root', type=Path, required=True)
BOOT_ARGS, _ = BOOT.parse_known_args()
ROOT = BOOT_ARGS.reader_root.resolve()
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 're/automation')]


def digest(raw):
    return sha256(raw).hexdigest()


def same(left, right):
    if type(left) in (float, int) and type(right) in (float, int):
        return isclose(left, right, rel_tol=1e-9, abs_tol=1e-6)
    if isinstance(left, (tuple, list)) and isinstance(right, (tuple, list)):
        return len(left) == len(right) and all(same(a,b) for a,b in zip(left,right,strict=True))
    return left == right


def coords(point):
    return [point.x,point.y,point.z]


def inspect(job):
    from convert import open_document
    from convert.adapters.solidworks.Container.Archive import ReadTag
    from convert.adapters.solidworks.Container.Container import SldprtArchive
    from convert.adapters.solidworks.Core.Adapter import NativePartModel
    from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
    from convert.adapters.solidworks.Core.Partition.PartTopology import LinearPartBox
    from ReaderEvidence import reader_evidence

    content=job['content'];native=job['native'];archive=SldprtArchive.from_bytes(content)
    model=NativePartModel(archive,None)
    owners=[value for value in model.features if value.name=='RecipeFeature']
    if len(owners)!=1:raise ValueError('Thin feature owner is ambiguous')
    owner=owners[0]
    operation=next(value for value in model.operations if value.object_id==owner.object_id)
    stream=archive.require(operation.native_stream)
    specs=[value for value in model.classes if value.name=='moThinSpec_c']
    if len(specs)!=1:raise ValueError('Thin specification class is ambiguous')
    spec=specs[0];tag=ReadTag(stream,spec.offset);spec_start=spec.offset+tag.size
    native_feature=next(value for value in native['feature_tree'] if value['name']=='RecipeFeature')
    native_operation=native_feature['operation']
    dimensions=[];checks=[]
    for value in owner.dimensions:
        if value.native_offset is None:raise ValueError('Feature dimension lacks scalar provenance')
        expected=next(item for item in native_feature['dimensions'] if item['name']==value.name)
        wire=struct.unpack_from('<d',stream,value.native_offset)[0]
        dimensions.append({'name':value.name,'native_value_m':value.native_value,'wire_value_m':wire,'scalar_offset':value.native_offset,'offset_from_thin_spec_body':value.native_offset-spec_start,'value_mm':value.value_mm})
        checks.append({'subject':'live_dimension/'+value.name,'native':expected['system_value'],'reader':wire,'agreement':same(expected['system_value'],wire)})
    options=dict(source_format='solidworks.sldprt',strict=True,include_tessellation=False)
    document=open_document(content,include_brep=True,**options)
    encoded=document.to_json(indent=None)
    repeat=open_document(content,include_brep=True,**options)
    if encoded!=repeat.to_json(indent=None):raise ValueError('Thin full read is nondeterministic')
    feature=next(value for value in document.feature_timeline if value.name=='RecipeFeature')
    definition=feature.definition
    body=document.bodies[0]
    geometry=document.brep
    geometric={'status':'unavailable','public_volume_mm3':body.topology.volume,'public_centroid_mm':body.attributes.get('solidworks.body_centroid_mm')}
    if geometry is not None:
        box=LinearPartBox(geometry)
        if box is None:raise ValueError('Thin decoded geometry has no linear bounds')
        mass=ReadPartMass(geometry,box)
        if mass is None:raise ValueError('Thin decoded geometry has no valid ring moments')
        raw_errors=geometry.validate(frozenset(value.id for value in document.bodies))
        geometric.update(status='decoded_geometry; neutral producer link qualification separate',
            derived_volume_mm3=mass.Volume,derived_center_mm=list(mass.Centroid),derived_bounds_mm=coords(box.minimum)+coords(box.maximum),
            faces=len(geometry.faces),edges=len(geometry.edges),vertices=len(geometry.vertices),
            body_links=[value.design_body_id for value in geometry.bodies],topology_errors=list(raw_errors))
        for field,actual in [('volume_mm3',mass.Volume),('center_of_mass_mm',list(mass.Centroid)),('bounds_mm',coords(box.minimum)+coords(box.maximum))]:
            checks.append({'subject':'decoded_geometry/'+field,'native':native[field],'reader':actual,'agreement':same(native[field],actual)})
    mode_candidates=[offset for offset in range(min(1800,len(stream)-spec_start-3)) if struct.unpack_from('<i',stream,spec_start+offset)[0]==native_operation['thin_type']]
    evidence=reader_evidence(json.loads(encoded))
    return {key:value for key,value in job.items() if key not in ('content','native')} | {
        'native_operation':native_operation,'native_dimensions':native_feature['dimensions'],'scalar_owners':dimensions,
        'native_profile_entities':next(value['entities'] for value in native['sketches'] if value['name']=='RecipeProfile'),
        'outer_class':next(value.name for value in model.classes if value.offset+6+len(value.name)==operation.native_offset),
        'thin_spec':{'class_offset':spec.offset,'body_offset':spec_start,'schema':tag.schema,'mode_i32_candidates_relative_to_body':mode_candidates},
        'public_definition_type':type(definition).__name__,'public_depth_mm':None if definition is None or definition.length is None else definition.length.value,
        'public_operation':str(feature.operation),'direction_resolved':definition is not None and definition.direction is not None,
        'archive_owner_spans':list(operation.archive_spans),'geometry':geometric,'checks':checks,
        'reader_record_counts':evidence['counts'],'unresolved_counts':dict(Counter(value['reason'] for value in evidence['unresolved'])),
        'full_read_deterministic':True,'fully_decoded_feature':False,'native_output_acceptance':'not_established'}


def main():
    parser=argparse.ArgumentParser(parents=[BOOT]);parser.add_argument('--evidence-root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--workers',type=int,default=4);args=parser.parse_args()
    if args.output.exists() or args.output.resolve().is_relative_to(HERE.parents[2]) or not 1<=args.workers<=4:raise ValueError('Use unused external output and one to four workers')
    pins_path=HERE.parent/'SolidWorksBossGeometry/ReaderPins.json';pins=json.loads(pins_path.read_bytes())
    for name,value in pins['files'].items():
        if digest((ROOT/name).read_bytes())!=value:raise ValueError('Frozen reader source differs: '+name)
    source_scope=json.loads((HERE.parent/'SolidWorksSemantics/InputScope.json').read_bytes());truth_path=HERE.parent/'SolidWorksSemantics/NativeTruth.json';truth=json.loads(truth_path.read_bytes())
    if digest(truth_path.read_bytes())!=source_scope['native_truth_sha256']:raise ValueError('Independent native truth differs')
    cases=[value for value in truth['cases'] if value['recipe']=='extrude-thin'];bundles={value['sha256']:value for batch in source_scope['batches'] for value in batch['bundles']};jobs=[]
    for case in cases:
        path=args.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];expected=bundles[case['bundle_sha256']];raw=path.read_bytes()
        if digest(raw)!=expected['sha256'] or len(raw)!=expected['size_bytes']:raise ValueError('Native bundle differs')
        before,after=(case['controls'][key] for key in ('healthy_control_before','healthy_control_after'))
        if before['native_sha256']!=after['native_sha256'] or before['body_count']<=0 or not same(before['volume_mm3'],after['volume_mm3']) or not same(before['center_of_mass_mm'],after['center_of_mass_mm']):raise ValueError('Healthy native controls differ')
        with zipfile.ZipFile(path) as archive:
            if set(archive.namelist())!={value['file'] for value in case['archives']}:raise ValueError('Native file roster differs')
            for file in case['archives']:
                content=archive.read(file['file'])
                if digest(content)!=file['sha256'] or len(content)!=file['size_bytes']:raise ValueError('Native file differs')
                jobs.append({'file':file['file'],'sha256':file['sha256'],'configuration_sha256':case['configuration_sha256'],'bundle_sha256':case['bundle_sha256'],'content':content,'native':case['native'][file['file']]})
    if len(jobs)!=40 or len(cases)!=4:raise ValueError('The selected40archive4case scope differs')
    with ProcessPoolExecutor(max_workers=args.workers,mp_context=get_context('spawn')) as executor:results=list(executor.map(inspect,jobs,chunksize=1))
    for name,value in pins['files'].items():
        if digest((ROOT/name).read_bytes())!=value:raise ValueError('Frozen reader source changed: '+name)
    candidates=set(results[0]['thin_spec']['mode_i32_candidates_relative_to_body'])
    for result in results[1:]:candidates.intersection_update(result['thin_spec']['mode_i32_candidates_relative_to_body'])
    report={'schema_version':1,'accepted_baseline_reader_revision':pins['accepted_source_revision'],'reader_pins_sha256':digest(pins_path.read_bytes()),'native_truth_sha256':digest(truth_path.read_bytes()),'inspector_sha256':digest(Path(__file__).read_bytes()),'cases':len(cases),'archives':len(results),'workers':args.workers,'agreements':sum(check['agreement'] for result in results for check in result['checks']),'mismatches':sum(not check['agreement'] for result in results for check in result['checks']),'mode_i32_candidates_relative_to_spec_body':sorted(candidates),'results':results,'semantic_qualification':False,'fully_decoded_features':0,'native_output_acceptance':'not_established'}
    args.output.mkdir(parents=True);(args.output/'Report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({key:value for key,value in report.items() if key!='results'}))


if __name__=='__main__':main()
