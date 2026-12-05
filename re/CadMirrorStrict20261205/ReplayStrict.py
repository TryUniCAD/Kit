import argparse
from hashlib import sha256
import json
import lzma
from math import isclose
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, required=True)
parser.add_argument('--reader-root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
root = args.root.resolve()
reader = args.reader_root.resolve()
output = args.output.resolve()
assert not output.exists() and not output.is_relative_to(root)
revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
pins = {path.relative_to(reader).as_posix(): sha256(path.read_bytes()).hexdigest() for base in ('src', 'Cli') for path in sorted((reader/base).rglob('*')) if path.is_file() and path.suffix in ('.py', '.json', '.xz')}
sys.path[:0] = [str(reader/'src'), str(reader/'Cli'), str(root/'re/automation')]
from convert import open_document
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from FusionReader import encode_document
from interchange.document.Models.DocumentModel import CadDocument
truthpath = root/'re/CadCampaign20261204/FusionSeedSemantics/InputScope.json'
truth = json.loads(truthpath.read_bytes())
cases = [case for case in truth['inputs'] if '/Mirror' in case['path']]
assert len(cases) == 2
if reader == root:
    binding = (root/'src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py').read_text()
    assert 'return ProjectMirror(Model, Source, Graph)' in binding
output.mkdir()
results = []
def near(actual, expected):
    if isinstance(actual, (tuple, list)):
        return len(actual) == len(expected) and all(near(a,b) for a,b in zip(actual,expected,strict=True))
    if type(actual) in (float,int) and type(expected) in (float,int):
        return isclose(actual, expected, abs_tol=1e-7, rel_tol=1e-10)
    return actual == expected
for case in cases:
    source = root/case['path']
    raw = source.read_bytes()
    assert sha256(raw).hexdigest() == case['sha256']
    model = ReadDocument(raw)
    indexed, _ = ReadIndexed(raw)
    assert tuple(EmitDocSegment(segment) for segment in model.Segments) == indexed.Streams
    graph = BuildGraph(model)
    try:
        document = open_document(source)
    except ValueError as error:
        assert source.name == 'MirrorBodyEditSeedWidthMm.f3d' and 'unqualified bulk stream slack' in str(error)
        results.append({'path': case['path'], 'sha256': case['sha256'], 'strict': 'refused', 'reason': str(error), 'segment_tails': [len(segment.BulkSlack) for segment in model.Segments]})
        continue
    assert source.name == 'MirrorBodyBaseline.f3d'
    encoded, wire = encode_document(document)
    assert wire['metadata']['kit.research_read_status'] == 'unqualified'
    assert encoded == encode_document(open_document(source))[0]
    assert CadDocument.from_json(document.to_json()) == document
    try:
        EncodeDocument(document)
    except ValueError as error:
        refusal = str(error)
    else:
        raise AssertionError('mirror writer unexpectedly accepted')
    native = case['native_observation']
    measured = []
    for body, expected in zip(document.bodies,native['native_final_bodies'],strict=True):
        bounds = body.topology.bounding_box
        assert bounds is not None
        item = {'bounding_box_mm': [[bounds.minimum.x,bounds.minimum.y,bounds.minimum.z],[bounds.maximum.x,bounds.maximum.y,bounds.maximum.z]], 'edges': body.topology.edge_count, 'faces': body.topology.face_count, 'vertices': body.topology.vertex_count, 'name': body.name, 'solid': body.topology.solid_count == 1, 'volume_mm3': body.topology.volume}
        assert near(item['bounding_box_mm'], expected['bounding_box_mm'])
        assert all(near(item[key],expected[key]) for key in ('edges','faces','vertices','name','solid','volume_mm3'))
        measured.append(item)
    assert len(measured) == native['native_final_body_count']
    assert near(sum(item['volume_mm3'] for item in measured), native['native_final_volume_mm3'])
    artifact = source.stem+'.DecodedDocument.json.xz'
    (output/artifact).write_bytes(lzma.compress(encoded))
    results.append({'path': case['path'], 'sha256': case['sha256'], 'strict': 'admitted_exposed_control', 'document': artifact, 'document_sha256': sha256(encoded).hexdigest(), 'repeat_exact': True, 'research_marker': wire['metadata']['kit.research_read_status'], 'writer_refusal': refusal, 'native_body_comparisons': measured, 'native_source_report_sha256': native['source_report_sha256'], 'parameters': len(document.parameters), 'selections': len(document.selections), 'feature_count': len(document.feature_timeline), 'dynamic_records': len(graph.ByClass('DynamicUpdateData')), 'status_records': len(graph.ByClass('DcStatus')), 'retained_history_states': [value.StateId for value in model.Bodies[0].History.States], 'snapshot_role_records': document.bodies[0].attributes['fusion.mirror.snapshot_role_sizes']})
assert all(sha256((reader/path).read_bytes()).hexdigest() == digest for path,digest in pins.items())
report = {'schema': 1, 'source_revision': revision, 'tool_sha256': sha256(Path(__file__).read_bytes()).hexdigest(), 'truth_path': truthpath.relative_to(root).as_posix(), 'truth_sha256': sha256(truthpath.read_bytes()).hexdigest(), 'reader_source_count': len(pins), 'reader_source_sha256': sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest(), 'central_patch_sha256': sha256((root/'re/CadMirrorStrict20261205/CentralBindings.patch.xz').read_bytes()).hexdigest(), 'source_state': 'actual integrated public SDK and CLI' if reader == root else 'exact external SDK overlay with seven explicit central binding edits', 'cases': results, 'strict_admitted': 1, 'strict_refused': 1, 'unused_holdouts': 0, 'completed_features': 0, 'native_calls': 0, 'model_calls': 0, 'confidence': 'exposed-control bounded implementation only; loader domains and independent unused same-family qualification remain unverified'}
(output/'Report.json').write_text(json.dumps(report,indent=2)+'\n')
(output/'SourcePins.json.xz').write_bytes(lzma.compress((json.dumps(pins,sort_keys=True,indent=2)+'\n').encode()))
print(json.dumps({key:value for key,value in report.items() if key != 'cases'}))
