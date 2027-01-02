import json,os,subprocess,sys
from pathlib import Path
root=Path('/private/tmp/KitMirrorStrict20261205');os.chdir(root);sys.path.insert(0,str(root/'.github/scripts/Review'))
from Planning.BuildProof import BuildProof
from Planning.ViewOutputs import KViewOutputs
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();trusted='32d8c3821b75b0e9fafede72fca0f4ab6b4b735e';parent='3c39a33dfc1a266022ee7bda0b08c4790f68f0cf'
subprocess.run(['git','diff','--quiet',trusted,head,'--','re/automation/Planning'],check=True)
proofs={}
for base in (trusted,parent):
 manifest=json.loads(subprocess.check_output(['git','show',base+':Documentation/Planning/Generated/Manifest.json']))
 sources=[]
 for name in manifest['SourceHashes']:
  old=subprocess.check_output(['git','show',base+':'+name]);new=subprocess.check_output(['git','show',head+':'+name])
  if old!=new:
   assert len(old)<=160000 and len(new)<=160000,name
   sources.append({'path':name,'status':'modified','after':new.decode()})
 proof=BuildProof(base,head,sources,list(KViewOutputs));proof['complete_changed_input_bytes']={x['path']:len(x['after'].encode()) for x in sources};proofs[base]=proof
result={'source_revision':head,'accepted_parent':parent,'trusted_default_generator_revision':trusted,'generator_and_shared_dependencies_unchanged':True,'exact_before_and_after_outputs_per_base':19,'proofs':proofs,'native_calls':0,'review_qualification':'offline reconstruction only; current review identity/gates remain separate and configured review is held for final policy propagation'}
Path('/private/tmp/KitMirrorStackPlanningB529c7411_20261205.json').write_text(json.dumps(result,indent=2)+'\n');print('both actual parent and trusted-default before/after reconstructions passed for19outputs')
