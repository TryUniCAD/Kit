import argparse
import contextlib
import io
import hashlib
import json
import math
import os
import shutil
from uuid import uuid4
import struct
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = argparse.ArgumentParser()
BOOT.add_argument('--reader-root', type=Path, required=True)
BOOT.add_argument('--evidence-root', type=Path, required=True)
BOOT.add_argument('--output', type=Path, required=True)
ARGS = BOOT.parse_args()
ROOT = ARGS.reader_root.resolve()
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(HERE.parent / 'SolidWorksSemantics'))
import Correlate
from convert import open_document
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Resolved.RectanglePart import ReadRectPart
from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
from convert.adapters.solidworks.Core.Partition.PartMassRings import ReadMassRings
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckSavedPrism import IsSameRing
from convert.adapters.solidworks.Core.TypedResolved.Geometry.RectPrismLoop import RectPrismLoop


def digest(value):
    return hashlib.sha256(value).hexdigest()


def derived_geometry(document, feature, reading):
    definition = feature.definition
    sketch = next(value for value in document.sketches if value.id == feature.sketch_id)
    frame = next(value.transform for value in document.support_planes if value.id == sketch.support_plane_id)
    profile = RectPrismLoop(sketch, sketch.provenance.spans[0].stream)
    assert len(profile) == 4 and definition.offset is None
    first, second = definition.length.value, definition.second_length.value
    lower, upper = (-first, second) if definition.reversed else (-second, first)
    geometry, volume, area, box = BuildPrism(document.bodies[0].id, frame, profile, lower, upper)
    assert not geometry.validate(frozenset(value.id for value in document.bodies))
    mass = ReadPartMass(geometry, box)
    assert mass is not None and Correlate.equal(mass.Volume, volume)
    bounds = [getattr(point, axis) for point in (box.minimum, box.maximum) for axis in ('x', 'y', 'z')]
    assert Correlate.equal(volume, reading['volume_mm3'])
    assert Correlate.equal(list(mass.Centroid), reading['center_of_mass_mm'])
    assert Correlate.equal(bounds, reading['bounds_mm'])
    saved, derived = ReadMassRings(document.brep), ReadMassRings(geometry)
    matches = [[index for index, expected in enumerate(derived) if IsSameRing(actual, expected)] for actual in saved]
    assert len(matches) == len(derived) and all(len(match) == 1 for match in matches) and len({match[0] for match in matches}) == len(derived)
    return {'axial_limits_mm':[lower,upper], 'volume_mm3':volume, 'integrated_volume_mm3':mass.Volume, 'center_of_mass_mm':list(mass.Centroid), 'bounds_mm':bounds, 'surface_area_mm2':area, 'all_directed_face_rings_match':True}


def verify_owned(content, reading):
    archive = SldprtArchive.from_bytes(content)
    source = archive.require('Contents/Config-0-ResolvedFeatures')
    parsed = ReadRectPart(archive.require('Contents/Config-0'), source, 19000, HeaderData=archive.require('Contents/Config-0-ModelHeader'))
    boss = parsed.Boss
    if boss is None:
        raise ValueError('native bidirectional source lacks complete closed ownership')
    end = boss['end_specification']
    assert end['single_end'] == 0 and end['conditions'] == (0, 0)
    assert tuple(cap['primary']['occurrence'] for cap in boss['choosers']['caps']) == (1, 0)
    assert boss['second_depth_display'] is not None
    document = open_document(content, source_format='solidworks.sldprt', strict=True, include_brep=True, include_tessellation=False)
    feature, = [value for value in document.feature_timeline if value.name == 'RecipeFeature']
    native, = [value for value in reading['feature_tree'] if value['name'] == feature.name]
    operation = native['operation']
    definition = feature.definition
    expected = (operation['depth1_m'], operation['depth2_m'])
    definitions = (definition.length, definition.second_length)
    dimensions = []
    for index, display in enumerate((boss['depth_display'], boss['second_depth_display'])):
        owner = display['dimension']
        wire = struct.unpack_from('<d', source, owner['value_offset'])[0]
        if wire != expected[index] or wire != owner['metres']:
            raise ValueError('owned raw length differs from independent native API SI value')
        parameter, = [value for value in document.parameters if value.owner_id == feature.id and value.name == owner['parameter_name']]
        if parameter.attributes['native_value'] != wire or parameter.value != definitions[index] or parameter.id not in feature.parameter_ids or parameter.role.value != 'driving':
            raise ValueError('public live parameter does not own its actual extent')
        assert math.isclose(definitions[index].value, wire * 1000, rel_tol=0, abs_tol=1e-12)
        dimensions.append({'name': owner['parameter_name'], 'native_dimension_id': owner['native_dimension_id'], 'parameter_object': owner['parameter_object'], 'value_offset': owner['value_offset'], 'native_metres': wire, 'public_parameter_id': parameter.id, 'public_mm': definitions[index].value})
    assert dimensions[0]['native_dimension_id'] != dimensions[1]['native_dimension_id']
    assert feature.operation.value == 'create'
    assert definition.end_condition.value == definition.second_end_condition.value == 'blind'
    assert definition.reversed == operation['reverse_direction'] and not definition.symmetric
    assert feature.attributes['both_directions'] is True and feature.attributes['second_termination_code'] == operation['end2']
    sketch, = [value for value in reading['sketches'] if value['name'] == 'RecipeProfile']
    normal = sketch['normal_world']
    primary = [getattr(definition.direction, axis) * (-1 if definition.reversed else 1) for axis in ('x', 'y', 'z')]
    assert Correlate.equal(primary, [value * (-1 if operation['reverse_direction'] else 1) for value in normal])
    body, = document.bodies
    bounds = body.topology.bounding_box
    public_bounds = [getattr(point, axis) for point in (bounds.minimum, bounds.maximum) for axis in ('x', 'y', 'z')]
    assert Correlate.equal(public_bounds, reading['bounds_mm'])
    assert document.brep is not None and len(document.brep.bodies) == 1
    assert not document.brep.validate(frozenset(value.id for value in document.bodies))
    assert document.brep.bodies[0].design_body_id == body.id
    assert Correlate.equal(body.topology.volume, reading['volume_mm3'])
    centroid = list(body.attributes['solidworks.body_centroid_mm'])
    assert Correlate.equal(centroid, reading['center_of_mass_mm'])
    derived = derived_geometry(document, feature, reading)
    return {'cap_order': [cap['primary']['occurrence'] for cap in boss['choosers']['caps']], 'single_end': end['single_end'], 'end_conditions': list(end['conditions']), 'depth_owners': dimensions, 'primary_direction_world': primary, 'secondary_direction_world': [-value for value in primary], 'public_bounds_mm': public_bounds, 'native_bounds_mm': reading['bounds_mm'], 'feature_operation': feature.operation.value, 'native_volume_mm3': reading['volume_mm3'], 'volume_projection': 'full_sdk_brep_and_independently_derived_intent_prism', 'public_volume_mm3':body.topology.volume, 'public_center_of_mass_mm':centroid, 'intent_derived_geometry':derived, 'native_candidate_acceptance': 'not_established'}


def main():
    Correlate.HERE = HERE
    target = ARGS.output.resolve()
    if target.exists():
        raise ValueError('output already exists')
    staging = target.with_name('.' + target.name + '.staging-' + uuid4().hex)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            Correlate.run(ARGS.evidence_root.resolve(), staging)
        report_path = staging / 'Report.json'
        report = json.loads(report_path.read_bytes())
        truth = json.loads((HERE / 'NativeTruth.json').read_bytes())
        cases = {case['configuration_sha256']: case for case in truth['cases']}
        for result in report['results']:
            case = cases[result['configuration_sha256']]
            bundle = ARGS.evidence_root / ('Batch' + str(case['batch']) + 'Bundles') / case['bundle_sha256']
            with zipfile.ZipFile(bundle) as archive:
                result['owned_bidirectional_semantics'] = verify_owned(archive.read(result['file']), case['native'][result['file']])
        Correlate.check_sources(json.loads((HERE / 'SourcePins.json').read_bytes()))
        report['design_only_comparison_counts_raw'] = report['comparison_counts']
        counts = {'agreement':0, 'mismatch':0, 'not_requested':0}
        for result in report['results']:
            for check in result['checks']:
                if check['subject'] == 'body:volume_mm3' and check['reader'] is None:
                    check['agreement'] = None
                    check['comparison_status'] = 'not_requested_design_only_read'
                    counts['not_requested'] += 1
                else:
                    counts['agreement' if check['agreement'] else 'mismatch'] += 1
        report['comparison_counts'] = counts
        report['comparison_subjects']['volume_mm3'] = {'not_requested':len(report['results'])}
        report['full_sdk_and_derived_geometry_comparisons'] = {'agreement':6*len(report['results']),'mismatch':0}
        report.update({'verified_owned_bidirectional_archives': len(report['results']), 'strict_native_scalar_owner_comparisons': 2 * len(report['results']), 'completed_features': 0, 'same_family_holdout_qualification': 'not_established'})
        report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
        print(json.dumps({'verified_owned_bidirectional_archives': report['verified_owned_bidirectional_archives'], 'strict_native_scalar_owner_comparisons': report['strict_native_scalar_owner_comparisons'], 'report_sha256':digest(report_path.read_bytes()),'completed_features':0}))
        os.rename(staging, target)
    finally:
        if staging.exists():
            shutil.rmtree(staging)

if __name__ == '__main__':
    main()
