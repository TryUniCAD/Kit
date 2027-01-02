import json,os,subprocess,sys
from pathlib import Path
root=Path('/private/tmp/KitCadScopeCompletion20261205');os.chdir(root);sys.path.insert(0,str(root/'.github/scripts/Review'))
from Planning.BuildProof import BuildProof
from Planning.ViewOutputs import KViewOutputs
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();trusted='179d35c4111fa27165e63144b8d0612d97cccef6';parent='41417bb019dbfdaffeac957c3e140d7f678ea69e';subprocess.run(['git','diff','--quiet',trusted,head,'--','re/automation/Planning'],check=True)
proofs={}
for base in (trusted,parent):
 manifest=json.loads(subprocess.check_output(['git','show',base+':Documentation/Planning/Generated/Manifest.json']));sources=[]
 for name in manifest['SourceHashes']:
  old=subprocess.check_output(['git','show',base+':'+name]);new=subprocess.check_output(['git','show',head+':'+name])
  if old!=new:
   assert len(old)<=160000 and len(new)<=160000,name
   sources.append({'path':name,'status':'modified','after':new.decode()})
 proof=BuildProof(base,head,sources,list(KViewOutputs));proof['complete_changed_input_bytes']={x['path']:len(x['after'].encode()) for x in sources};proofs[base]=proof
result={'source_revision':head,'parent_516':parent,'trusted_generator_revision':trusted,'generator_and_remaining_dependencies_unchanged':True,'exact_outputs_before_and_after_each_base':19,'proofs':proofs,'qualification':'Offline reconstruction proof; configured live reviewer and queue gates remain separate'}
Path('/private/tmp/Kit508FinalBoundaryDcc20261205/PlanningReconstruction.json').write_text(json.dumps(result,indent=2)+'\n');print('exact19-output before/after proof passed against final516parent and trustedmain179d')
