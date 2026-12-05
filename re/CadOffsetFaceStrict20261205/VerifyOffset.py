import argparse
from hashlib import sha256
import json
import lzma
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
root = args.root.resolve()
output = args.output.resolve()
assert not output.exists() and not output.is_relative_to(root)
output.mkdir()
revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
sources = {path.relative_to(root).as_posix(): sha256(path.read_bytes()).hexdigest() for path in (root / 'src').rglob('*') if path.is_file() and path.suffix in ('.py', '.json', '.xz')}
source_blob = (json.dumps(sources, sort_keys=True, indent=2) + '\n').encode()
(output / 'SourcePins.json.xz').write_bytes(lzma.compress(source_blob))
sys.path[:0] = [str(root / 'src'), str(root / 'Cli')]
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Offsets.ProjectOffset import ProjectOffset
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from interchange.Records.RecordSource import CadSource

source = root / 're/CadCampaign20261204/FusionNative/Inputs/OffsetFaceBaseline.f3d'
raw = source.read_bytes()
assert sha256(raw).hexdigest() == 'c2adc8db664923703019ea2bdaa7fc927607d6f18c80071fd00c00f7c2394a86'
source_record = CadSource('fusion', source.relative_to(root).as_posix(), sha256(raw).hexdigest())
first = ProjectOffset(ReadDocument(raw), source_record, BuildGraph(ReadDocument(raw)))
second = ProjectOffset(ReadDocument(raw), source_record, BuildGraph(ReadDocument(raw)))
assert first.to_json() == second.to_json()
(output / 'DecodedOffset.json').write_text(first.to_json())
truth_path = root / 're/CadCampaign20261204/FusionOperations/GroundTruth.json'
truth = json.loads(truth_path.read_bytes())
case = next(value for value in truth['cases'] if value['path'] == source.relative_to(root).as_posix())
assert case['sha256'] == sha256(raw).hexdigest()
assert first.bodies[0].topology.volume == case['volume_mm3']
bounds = first.bodies[0].topology.bounding_box
assert bounds is not None
center = [(getattr(bounds.minimum, axis) + getattr(bounds.maximum, axis)) / 2 for axis in ('x', 'y', 'z')]
assert center == case['center_of_mass_mm']
assert [feature.name for feature in first.feature_timeline] == [value['name'] for value in case['feature_history']]
model = ReadDocument(raw)
segments = []
with ZipFile(source) as archive:
 for segment in model.Segments:
  emitted = EmitDocSegment(segment)
  kind = segment.Metadata.Header.Segment.value
  prefix = f'FusionAssetName[Active]/{kind}1/'
  names = [name for name in archive.namelist() if name.endswith('BulkStream.dat') and f'/{kind}' in name]
  assert len(names) == 1
  assert archive.read(names[0]) == emitted.BulkData
  segments.append({'kind':kind,'bulk_sha256':sha256(emitted.BulkData).hexdigest(),'identical':True})

sdk = output / 'Sdk'
shutil.copytree(root / 'src', sdk / 'src', ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(root / 'Cli', sdk / 'Cli', ignore=shutil.ignore_patterns('__pycache__'))
dispatch = sdk / 'src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py'
before = dispatch.read_text()
binding = '    if Graph.ByClass("DcOffsetFacesFeature"):\n        return ProjectOffset(Model, Source, Graph)'
assert binding in before and 'from convert.adapters.Fusion.Native.Offsets.ProjectOffset import ProjectOffset' in before
after = before
assert dispatch.read_bytes() == (root / 'src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py').read_bytes()
environment = dict(os.environ)
environment['PYTHONPATH'] = os.pathsep.join((str(sdk / 'src'), str(sdk / 'Cli')))
commands = []
for name, expected in [('OffsetFaceBaseline',0),('OffsetFaceEditDistanceMm',1)]:
 target = output / (name + '.Cli.json')
 command = [sys.executable,'-m','KitCli','decode',str(source.with_name(name+'.f3d')),'--output',str(target)]
 result = subprocess.run(command,cwd=root,env=environment,capture_output=True,text=True,timeout=120)
 assert result.returncode == expected, result.stdout + result.stderr
 if expected:
  assert 'Native Offset strict projection retains unqualified bulk stream slack' in result.stderr and not target.exists()
 else:
  decoded = json.loads(target.read_bytes())
  assert decoded['partial'] is False and decoded['layer'] == 'neutral'
  assert decoded['document']['feature_timeline']['$tuple'][-1]['definition']['$type'] == 'FaceOffset'
 commands.append({'command':command,'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr,'published':target.exists()})
environment['PYTHONPATH'] = os.pathsep.join((str(root / 'src'),str(root / 'Cli')))
tests = subprocess.run([sys.executable,'-m','pytest','tests/Convert/Integration/Fusion/Offset','-q'],cwd=root,env=environment,capture_output=True,text=True,timeout=180)
assert tests.returncode == 0, tests.stdout + tests.stderr
assert sources == {path.relative_to(root).as_posix(): sha256(path.read_bytes()).hexdigest() for path in (root / 'src').rglob('*') if path.is_file() and path.suffix in ('.py', '.json', '.xz')}
report = {'source_revision':revision,'source_manifest_sha256':sha256(source_blob).hexdigest(),'tool_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_sha256':sha256(raw).hexdigest(),'native_truth_sha256':sha256(truth_path.read_bytes()).hexdigest(),'native_calls':0,'strict_control_projections':1,'unused_same_family_holdouts':0,'full_feature_scopes_completed':0,'repeat_identical':True,'segments':segments,'decoded':{'features':3,'bodies':1,'volume_mm3':first.bodies[0].topology.volume,'center_of_mass_mm':center,'area_mm2':first.bodies[0].topology.surface_area,'bounds_mm':[[getattr(bounds.minimum,axis) for axis in ('x','y','z')],[getattr(bounds.maximum,axis) for axis in ('x','y','z')]]},'dispatcher_overlay':{'root_unchanged':True,'before_sha256':sha256(before.encode()).hexdigest(),'after_sha256':sha256(after.encode()).hexdigest(),'scope':'byte-identical copied SDK with committed production dispatch; no overlay' },'commands':commands,'archive_integration':{'exit_code':tests.returncode,'stdout':tests.stdout,'stderr':tests.stderr},'limits':['one research-exposed positive top-face control','edited ACT tail remains refused','unused same-family native qualification pending','writer remains read-only','no native output acceptance claim']}
(output / 'Verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({key:report[key] for key in ['source_revision','strict_control_projections','repeat_identical','full_feature_scopes_completed','native_calls']}))
