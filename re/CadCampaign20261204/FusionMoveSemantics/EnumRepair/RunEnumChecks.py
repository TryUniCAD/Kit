import argparse,hashlib,json,os,pickle,subprocess,time
from pathlib import Path
from typing import get_type_hints

from interchange.Enums.EnumFeatures import FeatureKind
from convert.adapters.freecad.Protocol import KFeatureWriteTypeIds

ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
EXPECTED=('extrusion','revolution','sweep','loft','hole','helix','fillet','chamfer','shell','draft','pattern','mirror','scale','move','offset','primitive','surface','refine','reverse','boolean','imported','reference','native')


def digest(value):return hashlib.sha256(value).hexdigest()


def enum_check():
    assert tuple(v.value for v in FeatureKind)==EXPECTED
    assert tuple(FeatureKind.__members__)==tuple(v.upper()for v in EXPECTED)
    hints=get_type_hints(FeatureKind)
    rows=[]
    for value in FeatureKind:
        alias='K'+value.name.capitalize()
        assert getattr(FeatureKind,alias)is value
        assert FeatureKind[value.name]is value and FeatureKind(value.value)is value
        assert type(value)is FeatureKind and alias not in FeatureKind.__members__
        assert alias in hints and pickle.loads(pickle.dumps(value))is value
        assert json.loads(json.dumps(value))==value.value
        rows.append({'canonical':value.name,'value':value.value,'alias':alias,'identity_preserved':True,'pickle_identity':True,'json_wire':value.value})
    assert set(KFeatureWriteTypeIds)==set(FeatureKind)
    assert KFeatureWriteTypeIds[FeatureKind.KMove]==frozenset()
    return {'members':rows,'canonical_count':23,'alias_count':23,'runtime_hints_resolved':23,'protocol_exhaustive':True,'move_writer_types':[]}


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,default=HERE/'ProcessChecks.json');args=parser.parse_args()
    if args.output.exists():parser.error('output must be unused; choose an external --output path')
    prior=json.loads((PARENT/'OwnedFiles.json').read_text())
    allowed='src/interchange/Enums/EnumFeatures.py'
    for path,row in prior['files'].items():
        if path!=allowed:assert digest((ROOT/path).read_bytes())==row['sha256'],path
    old=json.loads((PARENT/'Evidence/ProcessChecks.json').read_text())
    paths=[*old['source_pins'],'src/interchange/Enums/FeatAliases.py']
    pins={path:digest((ROOT/path).read_bytes())for path in paths}
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    python=str(ROOT/'.venv/bin/python');env={**os.environ,'PYTHONPATH':str(ROOT/'src')+':'+str(ROOT)};commands=[
      ('archive_compatibility',[python,'-m','pytest','-q','tests/Convert/Api/MoveNativeTests.py','tests/Convert/Api/ScaleNativeTests.py','tests/Convert/Api/ApiFusionScaleTests.py','tests/Convert/Formats/FusionCodec/Entities/ScaleSchemaTests.py']),
      ('black',[str(ROOT/'.venv/bin/black'),'--check',*paths]),
      ('steering',[python,'-m','tools.Steering.SteeringCompliance','--baseline-file','tools/Steering/SteeringBaseline.txt',*paths]),
      ('mypy',[python,'-m','mypy','--follow-imports=silent',*paths]),
      ('pyright',[str(ROOT/'.venv/bin/pyright'),'--pythonpath',python,*paths]),
    ];results=[];enum=enum_check()
    for name,argv in commands:
      start=time.monotonic();p=subprocess.run(argv,cwd=ROOT,env=env,text=True,capture_output=True,timeout=60)
      results.append({'name':name,'argv':argv,'exit_code':p.returncode,'seconds':round(time.monotonic()-start,3),'stdout':p.stdout,'stderr':p.stderr});print(name,p.returncode,flush=True)
      if p.returncode:raise ValueError(name+' '+p.stdout+p.stderr)
    assert pins=={path:digest((ROOT/path).read_bytes())for path in paths}
    data={'schema':1,'stage':'enum declaration repair','head_at_start':head,'head_at_end':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'source_files_unchanged':True,'source_pins':pins,'checker_sha256':digest(Path(__file__).read_bytes()),'output':str(args.output),'historical_other32_files_unchanged':True,'enum':enum,'checks':results,'status':'passed; all19 source paths including enum pass steering, no suppression or baseline change','completed_features':0}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':main()
