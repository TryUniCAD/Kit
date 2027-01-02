import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
from shutil import copytree
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'re/automation'),str(ROOT/'src')]

from Ledger import Ledger
from Records import digest


def settle(ledger,job,records,outcome,root,artifacts=None):
    claim=ledger.claim('fixture:affected')
    assert claim['job']['id']==job
    result=dict(receipt=dict(job_id=job),result=dict(outcome=outcome,records=records))
    if artifacts is not None:
        result['result']['artifacts']=artifacts
    target=root/'Result.json'
    target.write_text(json.dumps(result))
    ledger.finish(job,claim['lease_token'],outcome,target,'affected replay process fixture',
                  output_root=root/'work' if artifacts is not None else None)
    return ledger.status(job)['jobs'][0]


def main(root):
    run=root/'Run'
    run.mkdir()
    native=next((ROOT/'re/automation/PairedCaptures/P01').glob('solidworks-*/P01-solidworks-baseline-a.SLDPRT'))
    data=native.read_bytes()
    source_pin=sha256(data).hexdigest()
    buffer=BytesIO()
    with ZipFile(buffer,'w') as archive:
        archive.writestr(native.name,data)
    bundle=buffer.getvalue()
    samples={}
    outcomes={}
    with Ledger(run/'Store',create=True) as ledger:
        for name,state,category,mode in (
            ('known','completed','sketch_arc','blind'),
            ('unsupported','completed',None,'blind'),
            ('failed','retry',None,'blind'),
            ('other','completed','other_category','blind'),
            ('mode','completed','sketch_arc','through_all'),
        ):
            case=dict(recipe='P01',parameters={},options=dict(end_condition=mode))
            identity='solidworks:'+name
            sample=dict(application='solidworks',feature='fixture:'+name,case=dict(case,id=name))
            samples[identity]=sample
            work=root/name/'work'
            work.mkdir(parents=True)
            (work/'Bundle.zip').write_bytes(bundle)
            common=dict(inputs={},tool_version='old-reader',rule_version='fixture@1',max_attempts=1)
            capture_id='capture:'+name
            ledger.submit_many([dict(common,id=capture_id,kind='capture.catalogue.solidworks.batch')])
            archives={native.name:dict(sha256=source_pin,size_bytes=len(data))}
            records=dict(application='solidworks',bundles={'bundle.0':archives},cases={identity:dict(case=case,native_verified=True)})
            artifact=dict(path='Bundle.zip',sha256=sha256(bundle).hexdigest(),size_bytes=len(bundle))
            capture=settle(ledger,capture_id,records,'completed',root/name,{'bundle.0':artifact})
            decode_id='decode:'+name
            inputs={'native.accepted':{'dependency':capture_id},'bundle':{'dependency':capture_id,'artifact':'bundle.0'}}
            ledger.submit_many([dict(common,id=decode_id,kind='catalogue.decode',inputs=inputs,depends_on=[capture_id],options=dict(application='solidworks'))])
            report=dict(file=native.name,source_sha256=source_pin,status='unresolved' if category else 'unsupported')
            if category:
                report.update(format_version='2026',unresolved=[dict(reason='missing_dimension',record_category=category,missing_capability='angle')])
            decode=settle(ledger,decode_id,dict(samples=[report]) if state=='completed' else {},state,root/name)
            outcomes[identity]=dict(status='failed' if state=='retry' else 'decode_unresolved',native_verified=True,jobs=[capture,decode])
    outcomes['solidworks:parked']=dict(status='failed',native_rejection='retained fixture native rejection')
    samples['solidworks:parked']=dict(application='solidworks',feature='fixture:parked',case={})
    plan=dict(samples=samples,mode='discovery',inputs_sha256=digest(samples))
    plan_path=run/'AuthoringPlan.json'
    plan_path.write_text(json.dumps(plan))
    (run/'CatalogueResult.json').write_text(json.dumps(dict(plan_sha256=plan['inputs_sha256'],samples=outcomes)))
    snapshot=root/'Snapshot.json'
    snapshot.write_text(json.dumps(dict(cohorts=[dict(run=str(run),hashes={'AuthoringPlan.json':sha256(plan_path.read_bytes()).hexdigest()})])))
    rule=dict(id='angle-rule',applicability=dict(format=['solidworks.sldprt'],version=['2026'],record_category=['sketch_arc'],
              feature_mode=['end_condition=blind'],diagnostic=['missing_dimension'],missing_capability=['angle']))
    rules=root/'Rules.json'
    rules.write_text(json.dumps([rule,rule]))
    command=[sys.executable,'-B',ROOT/'re/automation/AffectedReplay/SelectCases.py',snapshot,'--rules',rules,'--submit']
    copytree(run,root/'LatestSeed')
    first=root/'First.json'
    result=subprocess.run([str(x) for x in [*command,'--output',first]],capture_output=True,text=True,timeout=120)
    assert result.returncode==3,result.stdout+result.stderr
    selected=json.loads(first.read_bytes())
    assert {item['case']['sample'] for item in selected['selection']}=={'solidworks:known','solidworks:unsupported','solidworks:failed'}
    assert len(selected['index']['parked'])==1
    assert len(selected['submission']['submitted'])==3 and not selected['submission']['parked']
    assert all(len(entry['reasons'])==1 for entry in selected['selection'])
    with Ledger(run/'Store') as ledger:
        before=ledger.status()['jobs']
    repeated=root/'Repeated.json'
    result=subprocess.run([str(x) for x in [*command,'--output',repeated]],capture_output=True,text=True,timeout=120)
    assert result.returncode==3,result.stdout+result.stderr
    with Ledger(run/'Store') as ledger:
        assert ledger.status()['jobs']==before
        for job in before:
            if job['id'].startswith('capture:'):
                assert job['attempts']==1 and job['state']=='completed'
        assert ledger.status('decode:failed')['jobs'][0]['attempts']==1
        targeted=next(item['job'] for item in selected['submission']['submitted'] if item['source_decoder']=='decode:known')
        claim=ledger.claim('fixture:replay')
        assert claim is not None
        failed_id=claim['job']['id']
        result_path=root/'Exhausted.json'
        result_path.write_text(json.dumps(dict(receipt=dict(job_id=failed_id),result=dict(outcome='retry',records={}))))
        ledger.finish(failed_id,claim['lease_token'],'retry',result_path,'bounded decoder repair exhausted')
        ledger.submit_many([dict(id='dependent',kind='catalogue.decode',inputs={},depends_on=[failed_id],tool_version='fixture',rule_version='fixture')])
        assert ledger.status(failed_id)['jobs'][0]['state']=='failed'
        independent=ledger.claim('fixture:independent')
        assert independent is not None and independent['job']['id']!=failed_id
        assert ledger.status('dependent')['jobs'][0]['state']=='waiting_evidence'
    newer=root/'Newer'
    copytree(root/'LatestSeed',newer)
    with Ledger(newer/'Store') as ledger:
        spec=json.loads(ledger.db.execute("SELECT definition FROM jobs WHERE id='decode:unsupported'").fetchone()[0])
        spec['id']='resolved:unsupported'
        ledger.submit_many([spec])
        latest=settle(ledger,'resolved:unsupported',dict(samples=[dict(file=native.name,source_sha256=source_pin,status='read')]),'completed',root/'unsupported')
    latest_result=dict(plan_sha256=plan['inputs_sha256'],samples={'solidworks:unsupported':dict(status='read',jobs=[outcomes['solidworks:unsupported']['jobs'][0],latest])})
    (newer/'CatalogueResult.json').write_text(json.dumps(latest_result))
    manifest=json.loads(snapshot.read_bytes())
    manifest['cohorts'].append(dict(run=str(newer),hashes={'AuthoringPlan.json':sha256(plan_path.read_bytes()).hexdigest()}))
    snapshot.write_text(json.dumps(manifest))
    process=subprocess.run([str(x) for x in [*command,'--output',root/'Resolved.json']],capture_output=True,text=True,timeout=120)
    assert process.returncode==3,process.stdout+process.stderr
    resolved=json.loads((root/'Resolved.json').read_bytes())
    assert 'solidworks:unsupported' not in {entry['case']['sample'] for entry in resolved['selection']}
    assert len(resolved['index']['resolved'])==1
    narrow=dict(plan,samples={'solidworks:unsupported':samples['solidworks:unsupported']})
    narrow['inputs_sha256']=digest(narrow['samples'])
    latest_result['plan_sha256']=narrow['inputs_sha256']
    good_plan=json.dumps(narrow).encode()
    good_result=json.dumps(latest_result).encode()
    newest=root/'IndependentNewest'
    copytree(root/'LatestSeed',newest)
    independent_plan=dict(plan,samples={'solidworks:known':samples['solidworks:known']})
    independent_plan['inputs_sha256']=digest(independent_plan['samples'])
    independent_raw=json.dumps(independent_plan).encode()
    (newest/'AuthoringPlan.json').write_bytes(independent_raw)
    (newest/'CatalogueResult.json').write_text(json.dumps(dict(plan_sha256=independent_plan['inputs_sha256'],samples={'solidworks:known':outcomes['solidworks:known']})))
    manifest['cohorts'].append(dict(run=str(newest),hashes={'AuthoringPlan.json':sha256(independent_raw).hexdigest()}))
    for failure in ('missing_plan','corrupt_plan','plan_hash','missing_result','corrupt_result','result_plan'):
        (newer/'AuthoringPlan.json').write_bytes(good_plan)
        (newer/'CatalogueResult.json').write_bytes(good_result)
        manifest['cohorts'][1]['hashes']['AuthoringPlan.json']=sha256(good_plan).hexdigest()
        if failure=='missing_plan': (newer/'AuthoringPlan.json').unlink()
        if failure=='corrupt_plan':
            (newer/'AuthoringPlan.json').write_bytes(b'{')
            manifest['cohorts'][1]['hashes']['AuthoringPlan.json']=sha256(b'{').hexdigest()
        if failure=='plan_hash': manifest['cohorts'][1]['hashes']['AuthoringPlan.json']='0'*64
        if failure=='missing_result': (newer/'CatalogueResult.json').unlink()
        if failure=='corrupt_result': (newer/'CatalogueResult.json').write_bytes(b'{')
        if failure=='result_plan': (newer/'CatalogueResult.json').write_text(json.dumps(dict(latest_result,plan_sha256='0'*64)))
        snapshot.write_text(json.dumps(manifest))
        output=root/(failure+'.json')
        process=subprocess.run([str(x) for x in [*command,'--output',output]],capture_output=True,text=True,timeout=120)
        assert process.returncode==3,process.stdout+process.stderr
        actual=json.loads(output.read_bytes())
        expected={'solidworks:known'} if failure in ('missing_plan','corrupt_plan','plan_hash') else {'solidworks:known','solidworks:failed'}
        assert {x['case']['sample'] for x in actual['selection']}==expected,(failure,actual)
        assert actual['index']['parked']
    for label,observations in (
        ('unsupported',[dict(file=native.name,source_sha256=source_pin,status='unsupported')]),
        ('unresolved',[dict(file=native.name,source_sha256=source_pin,status='unresolved',unresolved=[dict(reason='missing_dimension')])]),
        ('read_with_gaps',[dict(file=native.name,source_sha256=source_pin,status='read',unresolved=[dict(reason='missing_dimension')])]),
        ('empty',[]),
        ('duplicate',[dict(file=native.name,source_sha256=source_pin,status='read')]*2),
    ):
        contradictory=root/('Contradictory_'+label)
        copytree(root/'LatestSeed',contradictory)
        with Ledger(contradictory/'Store') as ledger:
            spec=json.loads(ledger.db.execute("SELECT definition FROM jobs WHERE id='decode:unsupported'").fetchone()[0])
            spec['id']='claimed-read:'+label
            ledger.submit_many([spec])
            actual_decoder=settle(ledger,spec['id'],dict(samples=observations),'completed',root/'unsupported')
        (contradictory/'AuthoringPlan.json').write_bytes(good_plan)
        contradiction=dict(plan_sha256=narrow['inputs_sha256'],samples={'solidworks:unsupported':dict(status='read',jobs=[outcomes['solidworks:unsupported']['jobs'][0],actual_decoder])})
        (contradictory/'CatalogueResult.json').write_text(json.dumps(contradiction))
        manifest['cohorts'][1]=dict(run=str(contradictory),hashes={'AuthoringPlan.json':sha256(good_plan).hexdigest()})
        snapshot.write_text(json.dumps(manifest))
        output=root/('contradiction_'+label+'.json')
        process=subprocess.run([str(x) for x in [*command,'--output',output]],capture_output=True,text=True,timeout=120)
        assert process.returncode==3,process.stdout+process.stderr
        actual=json.loads(output.read_bytes())
        case=next(x['case'] for x in actual['selection'] if x['case']['sample']=='solidworks:unsupported')
        assert case['run']==str(contradictory) and case['decoder']['id']==actual_decoder['id']
        assert case['campaign_status']=='read' and case['status']=='decode_unresolved' and not case['resolved_read']
        assert not actual['index']['resolved']
    process=subprocess.run([sys.executable,'-B',str(ROOT/'re/automation/Acceptance/AffectedReplay/VerifyUnknownAxes.py'),str(root/'UnknownAxes')],capture_output=True,text=True,timeout=120)
    assert process.returncode==0,process.stdout+process.stderr
    print(json.dumps(dict(selected=3,formerly_unsupported_selected=True,failed_without_document_selected=True,
                         unknown_axes_controls=6,contradictory_read_controls=5,unreadable_newer_history_controls=6,resolved_history_suppressed=True,duplicates_suppressed=True,parked_scope_did_not_stop_selection=True,exhausted_scope_did_not_stop_claim=True,native_recaptures=0,timings=selected['timings'])))


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
