import argparse,hashlib,json,os,subprocess,time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
SOURCES=[*sorted((ROOT/'src/convert/adapters/Fusion/Native/Moves').glob('*.py')),ROOT/'src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py',ROOT/'tests/Convert/Api/MoveStrictSourceTests.py',ROOT/'tests/Convert/Api/MoveStrictProjectionTests.py']
DOCS=[ROOT/p for p in ('Documentation/Changes/Conversion/Fusion/History/FusionStrictMoveBaseline.md','Documentation/Gotchas/Conversion/Fusion/Snapshots/MoveSnapshotRolesUsePassiveOwnership.md','Documentation/Gotchas/Conversion/Fusion/History/MoveSeedPreservesUnderconstraint.md')]


def digest(value):return hashlib.sha256(value).hexdigest()


def pins():return {str(p.relative_to(ROOT)):digest(p.read_bytes())for p in SOURCES}


def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():p.error('output must be unused')
 before=pins();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();python=str(ROOT/'.venv/bin/python');env={**os.environ,'PYTHONPATH':str(ROOT/'src')+':'+str(ROOT)};files=list(before);rows=[]
 commands=[('archives',[python,'-m','pytest','-q','tests/Convert/Api/MoveStrictProjectionTests.py','tests/Convert/Api/MoveStrictSourceTests.py','tests/Convert/Api/MoveNativeTests.py','tests/Convert/Api/ScaleNativeTests.py','tests/Convert/Api/ApiFusionScaleTests.py','tests/Convert/Formats/FusionCodec/Entities/ScaleSchemaTests.py']),('black',[str(ROOT/'.venv/bin/black'),'--check',*files]),('steering',[python,'-m','tools.Steering.SteeringCompliance',*files]),('mypy',[python,'-m','mypy','--follow-imports=silent',*files]),('pyright',[str(ROOT/'.venv/bin/pyright'),'--pythonpath',python,*files]),('markdown',['node','/Users/jdharc/.npm/_npx/75399663b1768a01/node_modules/prettier/bin/prettier.cjs','--check',*[str(v)for v in DOCS]])]
 for name,argv in commands:
  start=time.monotonic();result=subprocess.run(argv,cwd=ROOT,env=env,text=True,capture_output=True,timeout=60)
  row={'name':name,'argv':argv,'seconds':round(time.monotonic()-start,3),'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr};rows.append(row);print(name,result.returncode,flush=True)
  if result.returncode:raise ValueError(name+' '+result.stdout+result.stderr)
 assert before==pins(),'source changed during checks'
 report={'schema':1,'stage':'strict Move closed baseline; edited ACT tail remains refused','head_at_start':head,'head_at_end':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'source_files_unchanged':True,'source_pins':before,'checker_sha256':digest(Path(__file__).read_bytes()),'checks':rows,'status':'passed','completed_features':0,'native_calls':0}
 a.output.parent.mkdir(exist_ok=True,parents=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':main()
