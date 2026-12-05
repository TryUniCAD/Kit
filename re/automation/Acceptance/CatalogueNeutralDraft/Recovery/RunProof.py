import copy,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
producer=Path('C:/Users/jdhar/.codex/worktrees/catalogue-neutral-draft-direction/Kit-main')
corrected=Path('C:/Users/jdhar/.codex/worktrees/catalogue-neutral-draft-roster/Kit-main')
old='0bcffa883fa56e3f01ef48b04733392a78e88ce2';new='e0b920986d97ba585cdf80f030a1086c53142e77'
run=Path('D:/KitRuns/NeutralDraftDirectionRun01');out=Path('D:/KitRuns/NeutralDraftRosterRecovery01')
changed='re/automation/CaptureTools/Catalogue/SolidWorks/CheckDraft.py'
if len(sys.argv)>1:
    task=json.loads(Path(sys.argv[1]).read_bytes());root=Path(task['root']);sys.path.insert(0,str(root/'re/automation'))
    from CaptureTools.Catalogue.SolidWorks.VerifySolid import VerifySolid
    case=Path(task['case']);value=json.loads((case/'ConfiguredCase.json').read_bytes())
    try: result=VerifySolid(value,case)
    except Exception as error: print(json.dumps({'accepted':False,'error':str(error)}))
    else: print(json.dumps({'accepted':True,'report':result}))
    raise SystemExit(0)
assert not out.exists();out.mkdir();(out/'Temp').mkdir()
env=os.environ.copy();env.update(TEMP=str(out/'Temp'),TMP=str(out/'Temp'),PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
for root,revision in ((producer,old),(corrected,new)):
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()==revision
    assert not subprocess.check_output(['git','status','--porcelain=v1'],cwd=root,text=True).strip()
native_prefixes=['re/automation/InferenceGrid/Authoring','re/automation/EncoderRoundTrip','re/automation/NativeAcceptance','re/automation/ApplicationWorkers','re/automation/CaptureTools/Catalogue/SolidWorks','re/automation/CaptureTools/Catalogue/Recipes']
changes=subprocess.check_output(['git','diff','--name-only',old,new,'--',*native_prefixes],cwd=corrected,text=True).splitlines();assert changes==[changed],changes
before=subprocess.check_output(['git','show',old+':'+changed],cwd=corrected)
after=subprocess.check_output(['git','show',new+':'+changed],cwd=corrected)
assert before.replace(b'Reading["parting_line_count"] != 0',b'Reading["parting_line_count"] != Reading["faces_to_draft_count"]')==after
baseline={str(p.relative_to(run)):sha(p) for p in run.rglob('*') if p.is_file()}
authority=Path('C:/Users/jdhar/Desktop/Kit-main/.rescratch/NeutralDraftRosterReadOnly20261205/GetterAuthority.json')
assert sha(authority)=='6856d282bea92967c68ae1e56664275ba4431596220e2bb55f9e0382a0215790'
def invoke(root,case,name):
    task=out/(name+'.input.json');task.write_text(json.dumps({'root':str(root),'case':str(case)}),encoding='utf-8')
    p=subprocess.run([sys.executable,'-B',__file__,str(task)],cwd=root,env=env,capture_output=True,text=True,timeout=90)
    (out/(name+'.stderr')).write_text(p.stderr,encoding='utf-8');assert p.returncode==0,p.stderr
    value=json.loads(p.stdout);(out/(name+'.json')).write_text(p.stdout,encoding='utf-8');return value
cases=sorted({p.parent.parent for p in (run/'Catalogue/NativeAttempts').rglob('measurements.json')});assert len(cases)==4
accepted=[];refusals=[];began=time.monotonic()
for index,case in enumerate(cases):
    legacy=invoke(producer,case,f'old-{index}');assert not legacy['accepted'] and legacy['error']=='SOLIDWORKS neutral draft face roster differs'
    current=invoke(corrected,case,f'new-{index}');assert current['accepted'],current
    accepted.append(current['report'])
base=cases[0];fixture=out/'TamperCase';shutil.copytree(base,fixture)
for phase in ('first','second'):
    p=fixture/(phase+'-native.json');d=json.loads(p.read_bytes())
    for row in d['retained_documents']:
        value=Path(row['path'])
        if value.is_relative_to(base):row['path']=str(fixture/value.relative_to(base))
    p.write_text(json.dumps(d),encoding='utf-8')
assert invoke(corrected,fixture,'fixture-positive')['accepted']
measure=fixture/'draft-neutral/measurements.json';receipt=fixture/'draft-neutral/receipt.json'
original=measure.read_bytes();original_receipt=receipt.read_bytes()
mutations=[('wrong-type','draft_type',2),('zero-faces','faces_to_draft_count',0),('zero-parting','parting_line_count',0),('mismatch-parting','parting_line_count',3),('false-direction','reverse_direction',False),('missing-faces','draft_faces',[])]
for name,key,value in mutations:
    d=json.loads(original);op=next(x for x in d['observations']['baseline']['feature_tree'] if x['name']=='RecipeFeature')['operation'];op[key]=value
    measure.write_text(json.dumps(d),encoding='utf-8');r=json.loads(original_receipt);r['measurement_receipt_sha256']=sha(measure);receipt.write_text(json.dumps(r),encoding='utf-8')
    got=invoke(corrected,fixture,'refuse-'+name);assert not got['accepted'],name;refusals.append({'case':name,'error':got['error']})
measure.write_bytes(original);receipt.write_bytes(original_receipt)
for name,field,value in [('owner','owner_equality',2),('normal','normal',[0,0,1]),('corners','points_mm',[[0,0,0]])]:
    d=json.loads(original);op=next(x for x in d['observations']['baseline']['feature_tree'] if x['name']=='RecipeFeature')['operation'];op['draft_faces'][0][field]=value
    measure.write_text(json.dumps(d),encoding='utf-8');r=json.loads(original_receipt);r['measurement_receipt_sha256']=sha(measure);receipt.write_text(json.dumps(r),encoding='utf-8')
    got=invoke(corrected,fixture,'refuse-face-'+name);assert not got['accepted'];refusals.append({'case':'face-'+name,'error':got['error']})
measure.write_bytes(original);receipt.write_bytes(original_receipt)
native=next((fixture/'draft-neutral').glob('*.SLDPRT'));raw=native.read_bytes();native.write_bytes(raw+b'x');got=invoke(corrected,fixture,'refuse-archive');assert not got['accepted'];refusals.append({'case':'archive','error':got['error']});native.write_bytes(raw)
assert baseline=={str(p.relative_to(run)):sha(p) for p in run.rglob('*') if p.is_file()}
sys.path.insert(0,str(corrected/'re/automation'))
from InferenceGrid.Authoring.PackNative import PackNative
bundles=[]
for index,report in enumerate(accepted):
    path,manifest=PackNative(out,report,f'Samples{index}.zip');bundles.append({'path':str(path),'sha256':sha(path),'archives':manifest})
record={'schema':1,'scope':'A08c-NeutralDraft','producer_revision':old,'verifier_revision':new,'original_programme_status':'failed','original_result_sha256':sha(run/'Catalogue/CatalogueResult.json'),'native_recapture':False,'originals_unchanged':True,'raw_parting_count_preserved':4,'getter_authority_sha256':sha(authority),'guard_change':{'path':changed,'before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':hashlib.sha256(after).hexdigest()},'reverified_cases':len(accepted),'native_archives':sum(len(x['archives']) for x in accepted),'tamper_refusals':refusals,'bundles':bundles,'original_capture_files':[{'path':str(run/p),'sha256':h} for p,h in baseline.items()],'seconds':time.monotonic()-began,'portable_complete':False,'controller_imported':False}
(out/'Recovery.json').write_text(json.dumps(record,indent=2)+'\n',newline='\n');print(json.dumps({'cases':len(accepted),'archives':record['native_archives'],'refusals':len(refusals),'seconds':record['seconds'],'recovery_sha256':sha(out/'Recovery.json')}))
