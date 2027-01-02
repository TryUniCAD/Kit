import argparse
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys

parser=argparse.ArgumentParser()
parser.add_argument('--root',type=Path,required=True)
parser.add_argument('--reader-root',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
a=parser.parse_args(); root=a.root.resolve(); reader=a.reader_root.resolve(); output=a.output.resolve()
assert not output.exists() and not output.is_relative_to(root)
revision=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
pins={p.relative_to(reader).as_posix():sha256(p.read_bytes()).hexdigest() for p in sorted((reader/'src').rglob('*')) if p.is_file() and p.suffix in ('.py','.json','.xz')}
sys.path[:0]=[str(reader/'src'),str(reader/'Cli')]
from convert import open_document
sys.path.insert(0,str(root/'re/automation'))
from FusionReader import encode_document
toolpins={name:sha256((root/'re/automation'/name).read_bytes()).hexdigest() for name in ('FusionReader.py','ReaderEvidence.py','Corpus.py','Evidence.py')}
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Holes.Geometry.HoleMeasures import HoleMeasures
from convert.adapters.Fusion.Native.Holes.ReadHoleGraph import ReadHoleGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.Formats.Fusion.Holes.SelectHole import SelectHole
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from interchange.Features.Hole.BoundHoleValues import GetHoleValues
truthpath=root/'re/CadCampaign20261204/FusionCurvedSemantics/InputScope.json'
truth=json.loads(truthpath.read_bytes())
cases=[x for x in truth['inputs'] if '/Hole' in x['path']]
assert len(cases)==3
results=[]; output.mkdir()
for case in cases:
 source=root/case['path']; raw=source.read_bytes(); assert sha256(raw).hexdigest()==case['sha256']
 model=ReadDocument(raw); indexed,_=ReadIndexed(raw)
 assert tuple(EmitDocSegment(s) for s in model.Segments)==indexed.Streams
 try:
  document=open_document(source)
 except ValueError as e:
  assert source.name!='HoleBaseline.f3d' and 'unqualified bulk stream slack' in str(e)
  results.append({'path':case['path'],'sha256':case['sha256'],'strict':'refused','reason':str(e),'completed_feature':False})
  continue
 assert source.name=='HoleBaseline.f3d'
 encoded,wire=encode_document(document); assert wire["metadata"]["kit.research_read_status"]=="unqualified"
 assert encoded==encode_document(open_document(source))[0]
 geometry=document.brep; assert geometry is not None
 feature=document.feature_timeline[-1]; params={x.id:x for x in document.parameters}; selections={x.id:x for x in document.selections}
 values=GetHoleValues(feature,feature.definition,params,selections)
 graph=BuildGraph(model);context,hole=SelectHole(graph);rectangle,stock=ReadMoveSketch(graph,context);proof=ReadHoleGraph(model,graph,rectangle,stock)
 volume,area,center,bounds=HoleMeasures(proof.Shape)
 native=case['native_observation']; expected=native['native_final_bodies'][0]
 from math import isclose
 def near(x,y):
  if isinstance(x,(tuple,list)):return len(x)==len(y) and all(near(v,w) for v,w in zip(x,y,strict=True))
  return isclose(x,y,abs_tol=1e-6,rel_tol=1e-9)
 measured={'body_count':len(document.bodies),'volume_mm3':volume,'surface_area_mm2':area,'center_mm':[center.x,center.y,center.z],'bounds_mm':[[bounds.minimum.x,bounds.minimum.y,bounds.minimum.z],[bounds.maximum.x,bounds.maximum.y,bounds.maximum.z]],'vertices':len(geometry.vertices),'edges':len(geometry.edges),'faces':len(geometry.faces)}
 expected_values={'body_count':native['native_final_body_count'],'volume_mm3':native['native_final_volume_mm3'],'surface_area_mm2':case['native_surface_area_mm2'],'center_mm':native['native_final_center_mm'],'bounds_mm':native['native_final_bounds_mm'],**{n:expected[n] for n in ('vertices','edges','faces')}}
 assert all(near(measured[k],v) for k,v in expected_values.items())
 predicted={}
 for field,amount in [('rHoleDiameter',values[0]/10),('rHoleDepth',values[1]/10),('rTipAngle',values[2])]:
  binding=ResolveField(graph,hole,field,'DcDoubleParameter'); parameter=ResolveField(graph,binding,'parameter','Parameter')
  assert amount==NumberValue(binding.Fields['value'])==NumberValue(parameter.Fields['value'])
  predicted[field]={'native_binding':binding.ObjectId,'parameter':parameter.ObjectId,'native_value':amount,'expression':params[parameter.Identity].expression.source,'unit':params[parameter.Identity].value.unit,'exact':True}
 filename=source.stem+'.DecodedDocument.json.xz'; compressed=lzma.compress(encoded);(output/filename).write_bytes(compressed)
 results.append({'path':case['path'],'sha256':case['sha256'],'strict':'admitted_exposed_control','document':filename,'document_sha256':sha256(encoded).hexdigest(),'compressed_sha256':sha256(compressed).hexdigest(),'repeat_exact':True,'native_comparisons':measured,'native_expected':expected_values,'authored_field_predictions':predicted,'history_features':len(document.feature_timeline),'sketch_constraints':len(document.sketches[0].constraints),'parameters':len(document.parameters),'selections':len(document.selections),'snapshot_role_records':document.bodies[0].attributes['fusion.hole.snapshot_role_records'],'completed_feature':False})
assert all(sha256((reader/p).read_bytes()).hexdigest()==h for p,h in pins.items())
assert all(sha256((root/'re/automation'/name).read_bytes()).hexdigest()==h for name,h in toolpins.items())
(output/'ResearchReaderPins.json.xz').write_bytes(lzma.compress((json.dumps(pins,sort_keys=True,indent=2)+'\n').encode()))
report={'schema':1,'pipeline_tools':toolpins,'tool_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'revision':revision,'source_state':'exact committed composed public SDK source; accepted offset parent 4c43eaad7fc2a0b95c4b19d195939d7d8e4a85d7','reader_source_count':len(pins),'reader_source_sha256':sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest(),'native_manifest_sha256':sha256(truthpath.read_bytes()).hexdigest(),'cases':results,'strict_admitted':1,'strict_refused':2,'native_calls':0,'unused_holdouts':0,'completed_features':0,'confidence':'bounded implementation on previously exposed controls; generalization and whole-family acceptance remain unqualified'}
(output/'Report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='cases'}))
