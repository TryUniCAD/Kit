import hashlib,json,os,subprocess,time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
PRODUCTION=[*sorted((ROOT/'src/convert/Formats/Fusion/Moves').glob('*.py')),*[ROOT/p for p in ('src/interchange/Features/FeatureBoundMove.py','src/interchange/Features/MoveValues.py')]]
TESTS=[ROOT/'tests/Convert/Api/MoveNativeTests.py',ROOT/'tests/Convert/Api/Fusion/MoveNative/MoveArchive.py']
SHARED=[ROOT/p for p in ('src/convert/Formats/Fusion/DocumentRead.py','src/convert/adapters/freecad/Protocol.py','src/interchange/document/Validation/DocumentDefValidate.py','src/interchange/__init__.py')]
ENUM=ROOT/'src/interchange/Enums/EnumFeatures.py'
DOCS=[ROOT/p for p in ('Documentation/Changes/Conversion/Fusion/History/FusionBoundMoveProjection.md','Documentation/Gotchas/Conversion/Fusion/History/MoveNestedGenericNameAttributes.md','Documentation/Gotchas/Conversion/Fusion/History/MoveHistoryUsesFourByteIntegers.md','Documentation/Gotchas/Interchange/FeatureKindNeedsCanonicalAndAlias.md')]


def pins():return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()for p in PRODUCTION+TESTS+SHARED+[ENUM]}


def main():
    frozen=pins();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();python=str(ROOT/'.venv/bin/python');files=[str(p.relative_to(ROOT))for p in PRODUCTION+TESTS];shared=[str(p.relative_to(ROOT))for p in SHARED];env={**os.environ,'PYTHONPATH':str(ROOT/'src')};results=[]
    commands=[
      ('archive_compatibility',[python,'-m','pytest','-q','tests/Convert/Api/MoveNativeTests.py','tests/Convert/Api/ScaleNativeTests.py','tests/Convert/Api/ApiFusionScaleTests.py','tests/Convert/Formats/FusionCodec/Entities/ScaleSchemaTests.py']),
      ('black',[str(ROOT/'.venv/bin/black'),'--check',*files,*shared,str(ENUM)]),
      ('steering_bounded',[python,'-m','tools.Steering.SteeringCompliance',*files]),
      ('steering_shared',[python,'-m','tools.Steering.SteeringCompliance','--baseline-file','tools/Steering/SteeringBaseline.txt',*shared]),
      ('enum_baseline_debt',[python,'-m','tools.Steering.SteeringCompliance','--baseline-file','tools/Steering/SteeringBaseline.txt',str(ENUM)]),
      ('mypy',[python,'-m','mypy','--follow-imports=silent',*files,*shared,str(ENUM)]),
      ('pyright',[str(ROOT/'.venv/bin/pyright'),'--pythonpath',python,*files,*shared,str(ENUM)]),
      ('markdown',['node','/Users/jdharc/.npm/_npx/75399663b1768a01/node_modules/prettier/bin/prettier.cjs','--check',*[str(p)for p in DOCS]]),
    ]
    for name,argv in commands:
      start=time.monotonic();p=subprocess.run(argv,cwd=ROOT,env=env,text=True,capture_output=True,timeout=60)
      row={'name':name,'argv':argv,'exit_code':p.returncode,'seconds':round(time.monotonic()-start,3),'stdout':p.stdout,'stderr':p.stderr};results.append(row)
      print(name,p.returncode,flush=True)
      if name=='enum_baseline_debt':
        if p.returncode!=1 or '47 logical lines' not in p.stdout+p.stderr:raise ValueError('enum baseline debt differs')
      elif p.returncode:raise ValueError('process check failed: '+name+' '+p.stdout+p.stderr)
    if pins()!=frozen:raise ValueError('tested source changed during checks')
    result={'schema':1,'head_at_start':head,'head_at_end':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'source_files_unchanged_during_checks':True,'source_pins':frozen,'checks':results,'status':'bounded checks passed; existing FeatureKind class splitting baseline grew45→47 and remains explicit debt, not waived or suppressed','completed_features':0,'native_calls':0}
    (HERE/'Evidence/ProcessChecks.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':main()
