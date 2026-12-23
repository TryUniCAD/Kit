import json
from hashlib import sha256
from math import isclose, isfinite
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'src'))
from convert.adapters.solidworks.Archive.Construction.Geometry.PlaneFrame import PlaneFrame
from convert.adapters.solidworks.Archive.Construction.Geometry.FrameXform import FrameXform

PACKET = Path(__file__).resolve().parent.parent
owners_path = PACKET / 'Evidence/ClosedOwners.json'
pilot_path = PACKET / 'Evidence/Pilot.json'
owners_raw = owners_path.read_bytes()
pilot_raw = pilot_path.read_bytes()
owners = json.loads(owners_raw)
pilot = {row['file']: row for row in json.loads(pilot_raw)['samples']}
rows = []
for source in owners['samples']:
    case = pilot[source['file']]
    if source['source_sha256'] != case['source_sha256'] or not source['owner_proof_complete']:
        raise ValueError('Evidence custody differs')
    parent = source['parent_frame']
    distance = source['live_parameter_metres']
    if not isfinite(distance) or distance <= 0:
        raise ValueError('Unmeasured sign domain')
    origin = tuple(a + distance * b for a, b in zip(parent['origin'], parent['normal']))
    frame = PlaneFrame(origin, tuple(parent['u']), tuple(parent['v']), tuple(parent['normal']))
    expected_inverse = FrameXform(frame)
    source_fields = source['source_ancillary_fields']
    root = tuple(source_fields['root'][axis] for axis in ('x', 'y', 'z'))
    normal = tuple(source_fields['normal'][axis] for axis in ('x', 'y', 'z'))
    actual_inverse = source_fields['f20']
    inverse_structure_equal = expected_inverse.keys() == actual_inverse.keys()
    inverse_values_equal = inverse_structure_equal and all(isclose(expected_inverse[key], actual_inverse[key], rel_tol=0, abs_tol=1e-12) for key in expected_inverse)
    support = case['support_plane']['transform']
    expected_frame = {'origin': [value * 1000 for value in origin], 'x_axis': parent['u'], 'y_axis': parent['v'], 'z_axis': parent['normal']}
    support_equal = all(isclose(expected_frame[key][index], support[key][axis], rel_tol=0, abs_tol=1e-8 if key == 'origin' else 1e-10) for key in expected_frame for index, axis in enumerate(('x', 'y', 'z')))
    native_equal = all(row['sdk_field'] in expected_frame and all(isclose(a, b, rel_tol=0, abs_tol=1e-8 if row['sdk_field'] == 'origin' else 1e-10) for a, b in zip(expected_frame[row['sdk_field']], row['native_value'])) for row in case['frame_comparisons']) and len(case['frame_comparisons']) == 4
    checks = {'source_root_matches_metre_origin': all(isclose(a, b, rel_tol=0, abs_tol=1e-12) for a, b in zip(root, origin)), 'source_normal_matches_parent_normal': normal == tuple(parent['normal']), 'complete_inverse_structure_equal': inverse_structure_equal, 'complete_inverse_values_equal': inverse_values_equal, 'neutral_all_twelve_coordinates_equal': support_equal, 'native_all_twelve_coordinates_equal': native_equal, 'live_parameter_matches_native': isclose(distance * 1000, case['native_current_offset_mm'], rel_tol=0, abs_tol=1e-8)}
    if not all(checks.values()):
        raise ValueError('Frame evidence comparison failed')
    rows.append({'file': source['file'], 'source_sha256': source['source_sha256'], 'parent_persistent_identity': source['parent_persistent_identity'], 'parent_axis': source['parent_axis'], 'live_offset_metres': distance, 'derived_world_frame_mm': expected_frame, 'expected_inverse_world_to_plane_metres': expected_inverse, 'source_raw_domain': {key: source_fields[key] for key in ('f50', 'f54', 'f58', 'f5c', 'f60', 'f64', 'fa0', 'fa4', 'fb4', 'has_fa8', 'old_e5')}, 'checks': checks, 'sign_flags_physically_interpreted': False})
if owners_path.read_bytes() != owners_raw or pilot_path.read_bytes() != pilot_raw:
    raise ValueError('Evidence changed')
print(json.dumps({'schema_version': 1, 'scope': 'positive_original_A_E_B_only', 'inspector_sha256': sha256(Path(__file__).read_bytes()).hexdigest(), 'owners_sha256': sha256(owners_raw).hexdigest(), 'pilot_sha256': sha256(pilot_raw).hexdigest(), 'frame_xform_sha256': sha256(Path(FrameXform.__code__.co_filename).read_bytes()).hexdigest(), 'source_units': 'm', 'neutral_units': 'mm', 'samples': rows, 'native_calls': 0, 'raw_cad_egress': False, 'full_document_json_egress': False, 'production_edits': 0, 'fully_decoded_features': 0}, sort_keys=True, indent=2, allow_nan=False))
