import hashlib,json,subprocess,sys
from pathlib import Path
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
old='0bcffa883fa56e3f01ef48b04733392a78e88ce2';new='e0b920986d97ba585cdf80f030a1086c53142e77'
producer=Path('C:/Users/jdhar/.codex/worktrees/catalogue-neutral-draft-direction/Kit-main')
corrected=Path('C:/Users/jdhar/.codex/worktrees/catalogue-neutral-draft-roster/Kit-main')
run=Path('D:/KitRuns/NeutralDraftDirectionRun01/Catalogue');output=Path('D:/KitRuns/NeutralDraftRosterRecovery01')
sys.path.insert(0,str(corrected/'re/automation'))
from Records import digest
from CaptureTools.Catalogue.SolidWorks.DesktopCheckpoints import CatalogueCheckpoints
from InferenceGrid.Authoring.NativeSources import SolidSourceSet
accepted_digest='8743f2cd345d2c157067431a8e1428bbd5ce8e1ddcc232d9417523f08f2db0ae'
artifact=run/'Store/objects'/accepted_digest[:2]/accepted_digest;assert sha(artifact)==accepted_digest
accepted=json.loads(artifact.read_bytes());records=accepted['result']['records'];execution=records['execution'];assert execution['tool_version']==old
pins=records['source_pins'];assert {p['path'] for p in pins}==set(SolidSourceSet(producer,old))==set(SolidSourceSet(corrected,new))
differences=[]
for pin in pins:
    p=producer/pin['path'];assert sha(p)==pin['sha256'] and p.stat().st_size==pin['size_bytes']
    if sha(corrected/pin['path'])!=pin['sha256']:differences.append(pin['path'])
assert differences==['re/automation/CaptureTools/Catalogue/SolidWorks/CheckDraft.py']
host=json.loads((run/'SolidWorksHost.json').read_bytes())
binding={'execution':execution,'source_pins_sha256':digest(pins),'host_sha256':digest(host),'native_binaries_sha256':{k:sha(host[k]) for k in ('executable','interop_assembly')}}
inspector=CatalogueCheckpoints.__new__(CatalogueCheckpoints);inspector.run=run;inspector.binding=binding;inspector.stock=producer/'re/solidworks/examples/.SLDPRT/example.SLDPRT'
allowed={digest(v['case']) for v in records['cases'].values()};inspections=[];seen=set()
for p in sorted((run/'NativeCheckpoints'/digest(binding)).glob('*.json')):
    raw=json.loads(p.read_bytes());assert p.stem==digest(raw) and raw['binding_sha256']==digest(binding) and raw['exhausted'] is None
    capture=run/raw['capture'];now,reports=inspector._inspect(capture,capture/raw['group_manifest'],allowed,None)
    assert {k:v for k,v in raw.items() if k!='outcomes'}=={k:v for k,v in now.items() if k!='outcomes'}
    assert set(raw['outcomes'])==set(now['outcomes'])==set(reports)
    assert set(raw['outcomes'].values())=={'SOLIDWORKS neutral draft face roster differs'} and set(now['outcomes'].values())=={None}
    assert not seen&reports.keys();seen.update(reports)
    inspections.append({'checkpoint':str(p),'sha256':sha(p),'original_outcomes':raw['outcomes'],'corrected_outcomes':now['outcomes'],'current_inspection_sha256':digest(now)})
assert len(inspections)==4 and seen==allowed
recovery=json.loads((output/'Recovery.json').read_bytes());assert recovery['producer_revision']==old and recovery['verifier_revision']==new and recovery['reverified_cases']==4
record={'schema':1,'producer_revision':old,'verifier_revision':new,'producer_accepted_artifact_sha256':accepted_digest,'capture_execution':execution,'capture_source_pins':pins,'verifier_source_pins':[{'path':p['path'],'sha256':sha(corrected/p['path']),'size_bytes':(corrected/p['path']).stat().st_size} for p in pins],'original_checkpoint_binding':binding,'checkpoint_inspections':inspections,'recovery_sha256':sha(output/'Recovery.json'),'recovered_qualification_cases':4,'raw_counts_preserved':True,'native_recaptured':False,'original_checkpoints_rewritten':False,'old_failed_status_preserved':True,'controller_imported':False,'portable_complete':False}
p=output/'Provenance.json';p.write_text(json.dumps(record,indent=2)+'\n',newline='\n');print(json.dumps({'provenance_sha256':sha(p),'producer_pins':len(pins),'checkpoint_inspections':len(inspections),'cases':4}))
