import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from math import isclose
from multiprocessing import get_context
from pathlib import Path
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
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    if type(left) in (float, int) and type(right) in (float, int):
        return isclose(left, right, rel_tol=1e-9, abs_tol=1e-6)
    if isinstance(left, (tuple, list)) and isinstance(right, (tuple, list)):
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right, strict=True))
    return left == right


def coords(point):
    return [point.x, point.y, point.z]


def bounds(box):
    return coords(box.minimum) + coords(box.maximum)


def verify_pins(pins):
    for name, expected in pins['files'].items():
        if digest((ROOT / name).read_bytes()) != expected:
            raise ValueError('Frozen reader source differs: ' + name)
    for name, module in tuple(sys.modules.items()):
        path = getattr(module, '__file__', None)
        if path and name.split('.')[0] in ('convert', 'interchange'):
            resolved = Path(path).resolve()
            if not resolved.is_relative_to(ROOT / 'src') or resolved.relative_to(ROOT).as_posix() not in pins['files']:
                raise ValueError('Reader imported an unpinned repository module: ' + name)


def projection_metrics(document):
    if document.brep is None or len(document.bodies) != 1:
        raise ValueError('Full public read lacks one decoded solid')
    body = document.bodies[0]
    geometry = document.brep
    identities = frozenset(value.id for value in document.bodies)
    errors = geometry.validate(identities)
    if errors or len(geometry.bodies) != 1 or geometry.bodies[0].design_body_id != body.id:
        raise ValueError('Decoded geometry has invalid design-body ownership: ' + str(errors))
    topology = body.topology
    if topology.volume is None or topology.bounding_box is None:
        raise ValueError('Full public read lacks complete geometric measures')
    return {'body_count': len(document.bodies), 'volume_mm3': topology.volume,
            'center_of_mass_mm': list(body.attributes['solidworks.body_centroid_mm']),
            'bounds_mm': bounds(topology.bounding_box), 'faces': len(geometry.faces),
            'edges': len(geometry.edges), 'vertices': len(geometry.vertices),
            'solid_regions': sum(region.solid for region in geometry.regions),
            'active_payload_id': body.attributes.get('parasolid_active_payload_id'),
            'topology_validation_errors': list(errors)}


def derive_prism(document):
    from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
    from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
    from convert.adapters.solidworks.Core.Partition.PartMassRings import ReadMassRings
    from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckSavedPrism import IsSameRing
    from convert.adapters.solidworks.Core.TypedResolved.Geometry.RectPrismLoop import RectPrismLoop
    from interchange.Enums.EnumFeatures import BooleanOp
    from interchange.Features.DistanceSpan import GetDistSpan
    from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature

    features = [feature for feature in document.feature_timeline if isinstance(feature.definition, ExtrudeFeature)]
    if len(features) != 1 or features[0].suppressed or features[0].operation != BooleanOp.KCreate:
        raise ValueError('Intent derivation requires one unsuppressed first-body extrusion')
    feature = features[0]
    definition = feature.definition
    if definition.length is None or definition.length.unit != 'mm' or definition.end_condition not in (ExtrudeEnd.KBlind, ExtrudeEnd.KMidPlane):
        raise ValueError('Intent derivation lacks an explicit supported native extent')
    if definition.second_length is not None or definition.draft_angle is not None or definition.up_to_reference:
        raise ValueError('Intent derivation refuses additional extent or draft branches')
    if definition.offset is not None and definition.offset.unit != 'mm':
        raise ValueError('Intent derivation requires an explicitly dimensioned start offset')
    sketch = next(value for value in document.sketches if value.id == feature.sketch_id)
    frame = next(value.transform for value in document.support_planes if value.id == sketch.support_plane_id)
    if sketch.provenance is None or not sketch.provenance.spans:
        raise ValueError('Intent derivation lacks the qualified source sketch')
    profile = RectPrismLoop(sketch, sketch.provenance.spans[0].stream)
    if len(profile) != 4 or definition.direction is None or not same(coords(definition.direction), coords(frame.z_axis)):
        raise ValueError('Intent derivation lacks its complete typed rectangle and actual normal')
    length = definition.length.value
    offset = 0.0 if definition.offset is None else definition.offset.value
    lower, upper = GetDistSpan(length if definition.symmetric or not definition.reversed else -length, None, offset,
                              'symmetric_full' if definition.symmetric else 'one_sided')
    geometry, volume, area, box = BuildPrism(document.bodies[0].id, frame, profile, lower, upper)
    errors = geometry.validate(frozenset(value.id for value in document.bodies))
    if errors:
        raise ValueError('Intent-derived geometry is invalid: ' + str(errors))
    mass = ReadPartMass(geometry, box)
    if mass is None or not same(mass.Volume, volume):
        raise ValueError('Intent-derived ring moments disagree with analytic prism volume')
    saved_rings, derived_rings = ReadMassRings(document.brep), ReadMassRings(geometry)
    matches = [[index for index, expected in enumerate(derived_rings) if IsSameRing(actual, expected)] for actual in saved_rings]
    if len(matches) != len(derived_rings) or any(len(match) != 1 for match in matches) or len({match[0] for match in matches}) != len(derived_rings):
        raise ValueError('Intent-derived directed face rings differ from the actual decoded partition')
    return {'volume_mm3': volume, 'integrated_volume_mm3': mass.Volume,
            'center_of_mass_mm': list(mass.Centroid), 'bounds_mm': bounds(box), 'surface_area_mm2': area,
            'faces': len(geometry.faces), 'edges': len(geometry.edges), 'vertices': len(geometry.vertices),
            'axial_limits_mm': [lower, upper], 'depth_mm': length, 'signed_start_offset_mm': offset,
            'symmetric_full_depth': definition.symmetric, 'reversed': definition.reversed,
            'sketch_id': sketch.id, 'support_frame': {key: coords(getattr(frame, key)) for key in ('origin', 'x_axis', 'y_axis', 'z_axis')},
            'all_directed_face_rings_match': True, 'topology_validation_errors': list(errors)}


def verify_one(job):
    from convert import open_document
    from ReaderEvidence import reader_evidence

    checks = []
    native = job['native']
    content = job['content']
    if digest(content) != job['sha256']:
        raise ValueError('Worker archive hash differs')
    options = dict(source_format='solidworks.sldprt', strict=True, include_tessellation=False)
    design = open_document(content, include_brep=False, **options)
    document = open_document(content, include_brep=True, **options)
    repeat = open_document(content, include_brep=True, **options)
    encoded = document.to_json(indent=None)
    if encoded != repeat.to_json(indent=None):
        raise ValueError('Full public read is nondeterministic')
    published = projection_metrics(document)
    derived = derive_prism(document)
    for key in ('body_count', 'volume_mm3', 'center_of_mass_mm', 'bounds_mm'):
        checks.append({'subject': 'full_public/' + key, 'native': native[key], 'reader': published[key], 'agreement': same(native[key], published[key])})
    for key in ('volume_mm3', 'center_of_mass_mm', 'bounds_mm'):
        checks.append({'subject': 'intent_derived/' + key, 'native': native[key], 'reader': derived[key], 'agreement': same(native[key], derived[key])})
    for key in ('faces', 'edges', 'vertices'):
        checks.append({'subject': 'partition_vs_intent/' + key, 'native': published[key], 'reader': derived[key], 'agreement': published[key] == derived[key]})
    evidence = reader_evidence(json.loads(encoded))
    return {key: value for key, value in job.items() if key not in ('content', 'native')} | {
        'deterministic_full_read': True, 'design_only': {'include_brep': False, 'geometry_status': 'not_requested',
            'brep_present': design.brep is not None, 'volumes': [body.topology.volume for body in design.bodies]},
        'full_public': published, 'intent_derived': derived, 'checks': checks,
        'agreements': sum(check['agreement'] for check in checks), 'mismatches': sum(not check['agreement'] for check in checks),
        'diagnostic_codes': [item.code for item in document.diagnostics],
        'unresolved_counts': dict(Counter(item['reason'] for item in evidence['unresolved'])),
        'fully_decoded_feature': False, 'native_output_acceptance': 'not_established'}


def main():
    parser = argparse.ArgumentParser(parents=[BOOT])
    parser.add_argument('--evidence-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.output.exists() or args.output.resolve().is_relative_to(HERE.parents[2]) or not 1 <= args.workers <= 4:
        raise ValueError('Use unused external output and one to four workers')
    pins_raw = (HERE / 'ReaderPins.json').read_bytes()
    pins = json.loads(pins_raw)
    verify_pins(pins)
    scope_path = HERE.parent / 'SolidWorksSemantics/InputScope.json'
    truth_path = HERE.parent / 'SolidWorksSemantics/NativeTruth.json'
    scope, truth = json.loads(scope_path.read_bytes()), json.loads(truth_path.read_bytes())
    if digest(truth_path.read_bytes()) != scope['native_truth_sha256']:
        raise ValueError('Independent native truth changed')
    selected = [case for case in truth['cases'] if case['recipe'] in ('extrude-midplane', 'extrude-offset-start')]
    bundles = {item['sha256']: item for batch in scope['batches'] for item in batch['bundles']}
    jobs = []
    for case in selected:
        item = bundles[case['bundle_sha256']]
        path = args.evidence_root / ('Batch' + str(case['batch']) + 'Bundles') / case['bundle_sha256']
        raw = path.read_bytes()
        if digest(raw) != item['sha256'] or len(raw) != item['size_bytes']:
            raise ValueError('Native bundle differs from its accepted bytes')
        for control in case['controls'].values():
            if control['body_count'] <= 0 or control['volume_mm3'] <= 0:
                raise ValueError('Native control is not healthy')
        before, after = (case['controls'][key] for key in ('healthy_control_before', 'healthy_control_after'))
        if before['native_sha256'] != after['native_sha256'] or not same(before['volume_mm3'], after['volume_mm3']) or not same(before['center_of_mass_mm'], after['center_of_mass_mm']):
            raise ValueError('Native healthy control pair differs')
        with zipfile.ZipFile(path) as archive:
            if set(archive.namelist()) != {file['file'] for file in case['archives']}:
                raise ValueError('Native bundle member roster differs')
            for file in case['archives']:
                name = file['file']
                if Path(name).name != name or '\\' in name or not name.endswith('.SLDPRT'):
                    raise ValueError('Unsafe native archive member')
                content = archive.read(name)
                if digest(content) != file['sha256'] or len(content) != file['size_bytes']:
                    raise ValueError('Native archive differs from accepted receipt')
                jobs.append({'recipe': case['recipe'], 'configuration_sha256': case['configuration_sha256'],
                    'file': name, 'sha256': file['sha256'], 'bundle_sha256': case['bundle_sha256'], 'native': case['native'][name], 'content': content})
    if len(jobs) != 120 or len(selected) != 13:
        raise ValueError('The selected120archive13case scope differs')
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=get_context('spawn')) as executor:
        results = list(executor.map(verify_one, jobs, chunksize=1))
    verify_pins(pins)
    if (HERE / 'ReaderPins.json').read_bytes() != pins_raw:
        raise ValueError('Reader pin manifest changed during verification')
    summary = {'schema_version': 1, 'accepted_source_revision': pins['accepted_source_revision'],
        'reader_pins_sha256': digest(pins_raw), 'native_truth_sha256': digest(truth_path.read_bytes()),
        'verifier_sha256': digest(Path(__file__).read_bytes()), 'workers': args.workers, 'cases': len(selected), 'archives': len(results),
        'by_recipe': dict(Counter(item['recipe'] for item in results)),
        'agreements': sum(item['agreements'] for item in results), 'mismatches': sum(item['mismatches'] for item in results),
        'all_full_reads_deterministic': all(item['deterministic_full_read'] for item in results),
        'design_only_geometry_status': 'not_requested', 'fully_decoded_features': 0, 'native_output_acceptance': 'not_established',
        'results': results}
    args.output.mkdir(parents=True)
    (args.output / 'Report.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({key: value for key, value in summary.items() if key != 'results'}))


if __name__ == '__main__':
    main()
