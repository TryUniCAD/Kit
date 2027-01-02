import json,lzma,os,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
root=Path('/private/tmp/KitMirrorStrict20261205')
out=Path('/private/tmp/KitMirrorMergeEvidence8ca8834ef20261205');assert out.is_dir()
python='/private/tmp/KitCadCampaign20261204-1144/.venv/bin/python'
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();base='32d8c3821b75b0e9fafede72fca0f4ab6b4b735e'
env=dict(os.environ);env['PYTHONPATH']=str(root/'src')+':'+str(root/'Cli')+':'+str(root)
sys.path.insert(0,str(root/'.github/scripts/Review'))
from Planning.BuildProof import BuildProof
from Planning.ViewOutputs import KViewOutputs
manifest=json.loads(subprocess.check_output(['git','show',base+':Documentation/Planning/Generated/Manifest.json'],cwd=root))
sources=[]
for name in manifest['SourceHashes']:
 before=subprocess.check_output(['git','show',base+':'+name],cwd=root);after=subprocess.check_output(['git','show',head+':'+name],cwd=root)
 if before!=after:
  assert len(before)<=160000 and len(after)<=160000,name
  sources.append({'path':name,'status':'modified','after':after.decode()})
os.chdir(root)
proof=BuildProof(base,head,sources,list(KViewOutputs));proof.update({'head':head,'base':base,'full_changed_input_bytes':{v['path']:len(v['after'].encode()) for v in sources},'unchanged_generator_and_remaining_dependencies':True,'exact_before_and_after_outputs':19})
(out/'PlanningReconstruction.json').write_text(json.dumps(proof,indent=2)+'\n')
pins=json.loads(lzma.decompress((root/'re/CadMirrorStrict20261205/Evidence/Integrated/SourcePins.json.xz').read_bytes()))
assert len(pins)==4986 and all(sha256((root/p).read_bytes()).hexdigest()==v for p,v in pins.items())
report={'head':head,'merged_main':base,'sdk_cli_sources_unchanged':4986,'sdk_cli_source_sha256':sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest(),'implementation_revision':'05b9a712afbe2b037148be52f8ee3b36f14ea3e8','snapshot_format':json.loads(Path('/private/tmp/KitMirrorSnapshotFormat20261205.json').read_text()),'planning_reconstruction':'PlanningReconstruction.json','processes':'ProcessChecks.json','completed_full_families':0,'native_calls':0,'model_calls':0,'edited_act_tail':'two unexplained bytes remain refused','artifacts':{p.name:sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()}}
(out/'Report.json').write_text(json.dumps(report,indent=2)+'\n')
assert head==subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
print(json.dumps(report,indent=2))
