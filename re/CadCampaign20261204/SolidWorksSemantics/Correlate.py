import argparse
import base64
import hashlib
import json
import math
import struct
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = argparse.ArgumentParser(add_help=False)
BOOT.add_argument('--reader-root', type=Path)
BOOT_ARGS, _ = BOOT.parse_known_args()
ROOT = BOOT_ARGS.reader_root.resolve() if BOOT_ARGS.reader_root else HERE.parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 're/automation'))
from convert import open_document
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KitDocStream
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Core.Native import EndSpec
from ReaderEvidence import reader_evidence


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()


def read_json(path):
    return json.loads(path.read_bytes())


def rows(document, name):
    return document[name]['$tuple']


def enum(value):
    return value.get('value') if isinstance(value, dict) and '$enum' in value else value


def scalar(value):
    return value.get('value') if isinstance(value, dict) else value


def vector(value):
    return [value[name] for name in ('x', 'y', 'z')]


def equal(left, right):
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    if isinstance(left, (float, int)) and isinstance(right, (float, int)):
        return math.isclose(left, right, rel_tol=1e-9, abs_tol=1e-6)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(equal(a, b) for a, b in zip(left, right, strict=True))
    return left == right


def compare(target, subject, expected, actual, source=None):
    target.append({'subject': subject, 'native': expected, 'reader': actual, 'agreement': equal(expected, actual), 'source': source})


def inventory(value, path=''):
    found = []
    if isinstance(value, dict):
        if '$bytes' in value:
            found.append({'path': path, 'bytes': len(base64.b64decode(value['$bytes'], validate=True))})
        else:
            for key, child in value.items():
                found.extend(inventory(child, path + '/' + key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(inventory(child, path + '/' + str(index)))
    return found


def native_frame(sketch):
    data = sketch['model_to_sketch_transform']
    if len(data) != 16 or data[12] != 1:
        raise ValueError('native sketch transform is not a unit-scale affine frame')
    return {'origin': [-1000 * math.fsum(data[9+j] * data[3*i+j] for j in range(3)) for i in range(3)], 'x_axis': [data[3*i] for i in range(3)], 'y_axis': [data[3*i+1] for i in range(3)], 'z_axis': [data[3*i+2] for i in range(3)]}


def world(plane, point):
    transform = plane['transform']
    origin, x, y = (vector(transform[key]) for key in ('origin', 'x_axis', 'y_axis'))
    return [origin[i] + point['x'] * x[i] + point['y'] * y[i] for i in range(3)]


def trim_measurement(measured):
    return {key: measured[key] for key in ('body_count', 'surface_body_count', 'bounds_mm', 'center_of_mass_mm', 'volume_mm3', 'units_code', 'configuration', 'sketches') if key in measured} | {'feature_tree': [{key: feature[key] for key in ('name', 'type', 'suppressed', 'parents', 'operation') if key in feature} | {'dimensions': [{key: dimension[key] for key in ('name', 'system_value', 'driven_state') if key in dimension} for dimension in feature['dimensions']]} for feature in measured['feature_tree']]}


def check_sources(pins):
    for module in list(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename and Path(filename).resolve().is_relative_to(ROOT / 'src'):
            relative = Path(filename).resolve().relative_to(ROOT).as_posix()
            if relative not in pins['files']:
                raise ValueError('loaded reader module is absent from sealed roster: ' + relative)
    for name, expected in pins['files'].items():
        if digest((ROOT / name).read_bytes()) != expected:
            raise ValueError('reader/correlator source pin differs: ' + name)


def check_native(case):
    before, after = (case['controls'][key] for key in ('healthy_control_before', 'healthy_control_after'))
    if before['native_sha256'] != after['native_sha256'] or before['body_count'] != after['body_count'] or before['body_count'] <= 0 or not equal(before['volume_mm3'], after['volume_mm3']) or not equal(before['center_of_mass_mm'], after['center_of_mass_mm']):
        raise ValueError('native healthy controls differ')
    for reading in case['native'].values():
        if reading['body_count'] < 0 or any(feature['suppressed'] for feature in reading['feature_tree'] if feature.get('operation')):
            raise ValueError('native input lacks unsuppressed feature evidence')


def correlate(content, file, native):
    archive = SldprtArchive.from_bytes(content)
    if KitDocStream in archive.streams:
        raise ValueError('embedded Kit documents are not independent native inputs')
    options = dict(source_format='solidworks.sldprt', strict=True, include_brep=False, include_tessellation=False)
    neutral = open_document(content, **options).to_json(indent=None)
    if neutral != open_document(content, **options).to_json(indent=None):
        raise ValueError('reader output changed on independent repeat')
    document = json.loads(neutral)
    evidence = reader_evidence(document)
    features = {feature['name']: feature for feature in rows(document, 'feature_timeline')}
    parameters = {(parameter['owner_id'], parameter['name']): parameter for parameter in rows(document, 'parameters')}
    sketches = {sketch['name']: sketch for sketch in rows(document, 'sketches')}
    planes = {plane['id']: plane for plane in rows(document, 'support_planes')}
    model = NativePartModel(archive, None)
    operations = {operation.name: operation for operation in model.operations}
    checks = []
    stored = []
    for native_feature in native['feature_tree']:
        feature = features.get(native_feature['name'])
        if feature is None:
            compare(checks, 'feature.present:' + native_feature['name'], True, False)
            continue
        for dimension in native_feature['dimensions']:
            parameter = parameters.get((feature['id'], dimension['name']))
            subject = 'dimension:' + native_feature['name'] + ':' + dimension['name']
            compare(checks, subject + ':present', True, parameter is not None)
            if parameter is None:
                continue
            expected = dimension['system_value'] * 1000
            compare(checks, subject + ':mm', expected, parameter['value']['value'], parameter['provenance'])
            compare(checks, subject + ':driving', dimension['driven_state'] == 2, enum(parameter['role']) == 'driving', parameter['provenance'])
            for span in parameter['provenance']['spans']['$tuple']:
                if span['record_kind'] == 'dimension-scalar' and span['length'] == 8:
                    raw_value = struct.unpack_from('<d', archive.require(span['stream']), span['offset'])[0]
                    compare(checks, subject + ':wire_m', dimension['system_value'], raw_value, span)
        operation = native_feature.get('operation')
        if not operation:
            continue
        definition = feature.get('definition') or {}
        own = operations.get(native_feature['name'])
        if own is not None:
            stream = archive.require(own.native_stream)
            end = EndSpec(stream, own.native_offset, own.native_end, model.classes)
            stored.append({'feature': native_feature['name'], 'native_object_id': own.object_id, 'stream': own.native_stream, 'operation_record_offset': own.native_offset, 'operation_record_end': own.native_end, 'family_code': own.family_code, 'operation_code': own.operation_code, 'schema_code': own.schema_code, 'end_record_offset': end.offset if end else None, 'direction_field_offset': end.offset + 12 if end else None, 'direction_code': own.direction_code, 'termination_field_offset': end.offset + 18 if end else None, 'termination_code': own.termination_code, 'api': operation})
        depth = operation.get('depth1_m', operation.get('depth_m'))
        compare(checks, 'operation:' + native_feature['name'] + ':depth1_mm', None if depth is None else depth * 1000, scalar(definition.get('length')), feature['provenance'])
        compare(checks, 'operation:' + native_feature['name'] + ':stored_reverse_flag', operation['reverse_direction'], bool(feature['attributes'].get('direction_code')) if feature['attributes'].get('direction_code') is not None else None, feature['provenance'])
        end_code = operation.get('end1', operation.get('end_condition'))
        expected_end = {0: 'blind', 1: 'through_all', 6: 'mid_plane'}.get(end_code, 'native:' + str(end_code))
        compare(checks, 'operation:' + native_feature['name'] + ':termination', expected_end, enum(definition.get('end_condition')), feature['provenance'])
        compare(checks, 'operation:' + native_feature['name'] + ':symmetric', end_code == 6, definition.get('symmetric'), feature['provenance'])
        if 'both_directions' in operation:
            compare(checks, 'operation:' + native_feature['name'] + ':depth2_mm', operation.get('depth2_m', 0) * 1000 if operation['both_directions'] else None, scalar(definition.get('second_length')), feature['provenance'])
        if operation.get('from_type') == 3:
            compare(checks, 'operation:' + native_feature['name'] + ':start_offset_mm', operation['offset_m'] * 1000 * (-1 if operation['offset_reverse'] else 1), scalar(definition.get('offset')), feature['provenance'])
        if operation.get('thin'):
            compare(checks, 'operation:' + native_feature['name'] + ':thin_definition_present', True, any('thin' in key for key in definition), feature['provenance'])
        if 'merge' in operation and native_feature['type'] == 'Extrusion':
            compare(checks, 'operation:' + native_feature['name'] + ':boolean', 'join' if operation['merge'] else 'create', enum(feature['operation']), feature['provenance'])
    for measured in native['sketches']:
        sketch = sketches.get(measured['name'])
        compare(checks, 'sketch:' + measured['name'] + ':present', True, sketch is not None)
        if sketch is None or sketch['support_plane_id'] not in planes:
            continue
        plane = planes[sketch['support_plane_id']]
        native_axes = native_frame(measured)
        for axis in ('origin', 'x_axis', 'y_axis', 'z_axis'):
            compare(checks, 'sketch:' + measured['name'] + ':frame_' + axis, native_axes[axis], vector(plane['transform'][axis]), plane['provenance'])
        for entity in sketch['entities']['$tuple']:
            segment = entity['attributes'].get('native_segment_id')
            matches = [item for item in measured['entities'] if item.get('id', [None])[0] == segment]
            if len(matches) != 1 or entity['geometry']['$type'] != 'LineGeometry':
                continue
            native_line = matches[0]
            if native_line['type'] != 0:
                continue
            points = [world(plane, entity['geometry'][key]) for key in ('start', 'end')]
            direct = equal(points[0], native_line['start_world_mm']) and equal(points[1], native_line['end_world_mm'])
            reverse = equal(points[1], native_line['start_world_mm']) and equal(points[0], native_line['end_world_mm'])
            compare(checks, 'sketch:' + measured['name'] + ':line_world:' + str(segment), True, direct or reverse, entity['provenance'])
    compare(checks, 'body:count', native['body_count'], len(rows(document, 'bodies')))
    if len(rows(document, 'bodies')) == 1:
        topology = rows(document, 'bodies')[0].get('topology') or {}
        bounds = topology.get('bounding_box')
        if 'bounds_mm' in native:
            compare(checks, 'body:bounds_mm', native['bounds_mm'], vector(bounds['minimum']) + vector(bounds['maximum']) if bounds else None)
        compare(checks, 'body:volume_mm3', native.get('volume_mm3'), topology.get('volume'))
    retained = inventory(document)
    return {'file': file, 'source_sha256': digest(content), 'neutral_sha256': digest(neutral.encode()), 'deterministic': True, 'portable_complete': False, 'native_acceptance': 'not_established', 'checks': checks, 'stored_operations': stored, 'unresolved_counts': dict(sorted(Counter(issue['reason'] for issue in evidence['unresolved']).items())), 'retained_native_values': retained, 'retained_native_bytes': sum(item['bytes'] for item in retained), 'reader_record_counts': evidence['counts'], 'archive_streams': [{'stream': name, 'decompressed_bytes': len(archive.require(name))} for name in sorted(archive.streams)]}


def run(evidence_root, output):
    if output.exists():
        raise ValueError('output already exists')
    scope, truth, pins = (read_json(HERE / name) for name in ('InputScope.json', 'NativeTruth.json', 'SourcePins.json'))
    check_sources(pins)
    if digest((HERE / 'NativeTruth.json').read_bytes()) != scope['native_truth_sha256']:
        raise ValueError('native truth differs from frozen input scope')
    cases = {case['configuration_sha256']: case for case in truth['cases']}
    result = []
    historical = Counter()
    for batch in scope['batches']:
        report_bytes = (evidence_root / batch['report']).read_bytes()
        if digest(report_bytes) != batch['report_sha256'] or digest((ROOT / batch['verification']).read_bytes()) != batch['verification_sha256']:
            raise ValueError('native report or independent acceptance receipt differs')
        native = {case['configuration_sha256']: case for case in json.loads(report_bytes)['cases'] if 'native_rejection' not in case}
        for old in batch['decode_results']:
            raw = (evidence_root / ('Batch' + str(batch['batch']) + 'DecodeResults') / old['name']).read_bytes()
            if digest(raw) != old['sha256'] or len(raw) != old['size_bytes']:
                raise ValueError('original deterministic decode result differs')
            decoded = json.loads(raw)
            for item in decoded['result']['records']['samples']:
                historical.update({issue['reason'] for issue in item['unresolved']})
        for bundle in batch['bundles']:
            case = cases[bundle['configuration_sha256']]
            check_native(case)
            captured = native[case['configuration_sha256']]
            if {name: trim_measurement(value) for name, value in captured['measurements']['observations']['reopened_files'].items()} != case['native']:
                raise ValueError('sanitized native observations differ from raw pinned report')
            path = evidence_root / ('Batch' + str(batch['batch']) + 'Bundles') / bundle['sha256']
            raw = path.read_bytes()
            if digest(raw) != bundle['sha256'] or len(raw) != bundle['size_bytes']:
                raise ValueError('native bundle differs from its accepted bytes')
            with zipfile.ZipFile(path) as archive:
                expected = {item['file']: item for item in case['archives']}
                if len(archive.namelist()) != len(expected) or set(archive.namelist()) != set(expected):
                    raise ValueError('native bundle member roster differs')
                for name in sorted(expected):
                    if Path(name).name != name or '\\' in name or not name.endswith('.SLDPRT'):
                        raise ValueError('unsafe native bundle member')
                    content = archive.read(name)
                    if digest(content) != expected[name]['sha256'] or len(content) != expected[name]['size_bytes']:
                        raise ValueError('native archive differs from accepted receipt')
                    result.append({'configuration_sha256': case['configuration_sha256'], 'recipe': case['recipe'], 'bundle_sha256': bundle['sha256'], **correlate(content, name, case['native'][name])})
            print('correlated ' + str(len(result)) + ' archives', flush=True)
    if len(result) != scope['expected_archives'] or len(cases) != scope['expected_cases']:
        raise ValueError('correlation input count differs from frozen scope')
    check_sources(pins)
    counts = Counter()
    subjects = {}
    for item in result:
        for check in item['checks']:
            status = 'agreement' if check['agreement'] else 'mismatch'
            counts[status] += 1
            key = check['subject'].split(':')[-1]
            subjects.setdefault(key, Counter())[status] += 1
    report = {'schema_version': 1, 'status': 'unresolved', 'capture_source_revision': scope['capture_source_revision'], 'reader_source_revision': pins['source_revision'], 'observed_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=HERE.parents[2], text=True).strip(), 'source_patch_pending_commit': pins.get('source_patch_pending_commit', False), 'reader_python': sys.version, 'source_pins_sha256': digest((HERE / 'SourcePins.json').read_bytes()), 'input_scope_sha256': digest((HERE / 'InputScope.json').read_bytes()), 'native_truth_sha256': digest((HERE / 'NativeTruth.json').read_bytes()), 'cases': len(cases), 'archives': len(result), 'driving_edit_archives': sum(len(case['driving_edits']) for case in cases.values()), 'native_api_builds': ['34.4.1.1011'], 'fully_decoded_features': 0, 'portable_complete': False, 'new_confirmed_rules': 0, 'native_candidate_acceptance': 'not_established', 'comparison_counts': dict(counts), 'comparison_subjects': {key: dict(value) for key, value in sorted(subjects.items())}, 'retained_native_bytes': sum(item['retained_native_bytes'] for item in result), 'original_unresolved_archive_counts': dict(sorted(historical.items())), 'results': result}
    output.mkdir(parents=True)
    (output / 'Report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'results'}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description='Correlate frozen accepted native SOLIDWORKS archives with native API measurements')
    parser.add_argument('--reader-root', type=Path)
    parser.add_argument('--evidence-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.evidence_root.resolve(), args.output.resolve())


if __name__ == '__main__':
    main()
