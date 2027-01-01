import argparse, dataclasses, hashlib, io, json, lzma, os, subprocess, sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
root, output = args.root.resolve(), args.output.resolve()
assert not output.exists() and not output.is_relative_to(root)
output.mkdir()
revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
sys.path[:0] = [str(root/'src'), str(root/'Cli'), str(root)]
from convert import open_document
from convert.adapters.Fusion.Bridge.EncodeDocument import EncodeDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Offsets.ProjectOffset import ProjectOffset
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from interchange.Records.RecordSource import CadSource
from tests.Convert.Integration.Fusion.Offset.OffsetCloneArchive import MakeOffsetClone
from tests.Convert.Integration.Fusion.Offset.OffsetCloneFault import AlterClone

source = root/'re/CadCampaign20261204/FusionNative/Inputs/OffsetFaceBaseline.f3d'
edited = source.with_name('OffsetFaceEditDistanceMm.f3d')
payload = MakeOffsetClone(source.read_bytes())
document = open_document(io.BytesIO(payload), source_format='fusion.f3d')
repeat = open_document(io.BytesIO(payload), source_format='fusion.f3d')
assert document.to_json() == repeat.to_json()
decoded = document.to_json().encode()
(output/'FramedRetainedOffset.DecodedDocument.json.xz').write_bytes(lzma.compress(decoded))
try:
    EncodeDocument(document)
except ValueError as error:
    writer_refusal = str(error)
else:
    raise AssertionError('writer unexpectedly admitted the read-only projection')
native = ReadDocument(edited.read_bytes())
try:
    open_document(io.BytesIO(edited.read_bytes()), source_format='fusion.f3d')
except ValueError as error:
    actual_refusal = str(error)
    assert 'unqualified bulk stream slack' in actual_refusal
else:
    raise AssertionError('actual edited source unexpectedly admitted')
assert tuple(len(segment.BulkSlack) for segment in native.Segments) == (0, 2, 0)
isolated = dataclasses.replace(native, Segments=tuple(dataclasses.replace(segment, BulkSlack=b'') for segment in native.Segments))
provisional = ProjectOffset(isolated, CadSource('fusion', str(edited), hashlib.sha256(edited.read_bytes()).hexdigest()), BuildGraph(isolated))
assert provisional.bodies[0].topology.volume == 10400
environment = {**os.environ, 'PYTHONPATH': os.pathsep.join((str(root/'src'), str(root/'Cli')))}
commands = []
for case in ('none', 'attribute', 'geometry', 'edited'):
    current = edited.read_bytes() if case == 'edited' else payload if case == 'none' else AlterClone(payload, case)
    asset = output/f'{case}.f3d'
    asset.write_bytes(current)
    target = output/f'{case}.Decoded.json'
    command = [sys.executable, '-m', 'KitCli', 'decode', str(asset), '--output', str(target)]
    result = subprocess.run(command, cwd=root, env=environment, capture_output=True, text=True, timeout=120)
    assert result.returncode == (0 if case == 'none' else 1), result.stdout+result.stderr
    assert target.exists() is (case == 'none')
    commands.append({'case':case,'command':command,'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr,'output_exists':target.exists()})
pins = {str(path.relative_to(root)):hashlib.sha256(path.read_bytes()).hexdigest() for folder in ('src','Cli') for path in sorted((root/folder).rglob('*')) if path.is_file() and path.suffix in ('.py','.json','.xz') and '__pycache__' not in path.parts}
pins.update({str(path.relative_to(root)):hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted((root/'tests/Convert/Integration/Fusion/Offset').glob('*.py'))})
encoded_pins = (json.dumps(pins, sort_keys=True, indent=2)+'\n').encode()
(output/'SourcePins.json.xz').write_bytes(lzma.compress(encoded_pins))
report = {'source_revision':revision,'tool_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins':len(pins),'source_pins_sha256':hashlib.sha256(encoded_pins).hexdigest(),'source_control_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'edited_sha256':hashlib.sha256(edited.read_bytes()).hexdigest(),'repeat_exact':True,'framed_duplicate':{'volume_mm3':document.bodies[0].topology.volume,'features':len(document.feature_timeline),'bodies':len(document.bodies),'decoded_sha256':hashlib.sha256(decoded).hexdigest(),'writer_refusal':writer_refusal},'actual_edited_source':{'production_admission':False,'reason':actual_refusal,'act_slack_lengths':[len(s.BulkSlack) for s in native.Segments]},'research_only_isolation':{'unproven_assumption':'Discarded ACT2-byte slack IN MEMORY ONLY to isolate downstream semantics; no accepted or emitted edited document','all_downstream_projection_checks_pass':True,'provisional_volume_mm3':provisional.bodies[0].topology.volume,'complete_feature_families':0},'commands':commands,'native_calls':0,'model_calls':0,'completed_features':0,'unused_same_family_holdouts':0}
(output/'ReplayReport.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'source_revision':revision,'pins':len(pins),'sdk_repeat_exact':True,'cli_cases':len(commands),'actual_edit_admitted':False,'research_only_downstream_pass':True,'native_calls':0}))
