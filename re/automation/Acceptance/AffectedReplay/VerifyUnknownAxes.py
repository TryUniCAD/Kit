import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

from VerifySelection import ROOT, settle
from Ledger import Ledger
from Records import digest


def main(root):
    root.mkdir()
    run=root/'Run'
    run.mkdir()
    native=next((ROOT/'re/automation/PairedCaptures/P01').glob('solidworks-*/P01-solidworks-baseline-a.SLDPRT'))
    content=native.read_bytes()
    source=sha256(content).hexdigest()
    names=[native.name,'Second.SLDPRT']
    buffer=BytesIO()
    with ZipFile(buffer,'w') as archive:
        for name in names: archive.writestr(name,content)
    bundle=buffer.getvalue()
    samples={}
    outcomes={}
    with Ledger(run/'Store',create=True) as ledger:
        for label in ('diagnostic_partial','diagnostic_issue','diagnostic_known','mode_missing','mode_partial','mode_known'):
            identity='solidworks:'+label
            options={} if label=='mode_missing' else {'extent':'one_side'} if label=='mode_partial' else {'end_condition':'through_all'}
            case=dict(recipe='P01',parameters={},options=options)
            samples[identity]=dict(application='solidworks',feature=label,case=dict(case,id=label))
            work=root/label/'work'
            work.mkdir(parents=True)
            (work/'Bundle.zip').write_bytes(bundle)
            common=dict(inputs={},tool_version='old-reader',rule_version='fixture@1',max_attempts=1)
            capture_id='capture:'+label
            ledger.submit_many([dict(common,id=capture_id,kind='capture.catalogue.solidworks.batch')])
            records=dict(application='solidworks',cases={identity:dict(case=case,native_verified=False)},bundles={'bundle.0':{name:dict(sha256=source,size_bytes=len(content)) for name in names}})
            artifact=dict(path='Bundle.zip',sha256=sha256(bundle).hexdigest(),size_bytes=len(bundle))
            capture=settle(ledger,capture_id,records,'completed',root/label,{'bundle.0':artifact})
            decode_id='decode:'+label
            ledger.submit_many([dict(common,id=decode_id,kind='catalogue.decode',inputs={'native.accepted':{'dependency':capture_id},'bundle':{'dependency':capture_id,'artifact':'bundle.0'}},depends_on=[capture_id],options=dict(application='solidworks'))])
            reports=[dict(file=name,source_sha256=source,status='unresolved',unresolved=[dict(reason='other_diagnostic' if label.startswith('diagnostic') else 'missing_dimension')]) for name in names]
            if label=='diagnostic_partial': reports[1].pop('unresolved')
            if label=='diagnostic_issue': reports[1]['unresolved'].append({})
            decoder=settle(ledger,decode_id,dict(samples=reports),'completed',root/label)
            outcomes[identity]=dict(status='decode_unresolved',jobs=[capture,decoder])
    plan=dict(samples=samples,mode='discovery',inputs_sha256=digest(samples))
    raw=json.dumps(plan).encode()
    (run/'AuthoringPlan.json').write_bytes(raw)
    (run/'CatalogueResult.json').write_text(json.dumps(dict(plan_sha256=plan['inputs_sha256'],samples=outcomes)))
    snapshot=root/'Snapshot.json'
    snapshot.write_text(json.dumps(dict(cohorts=[dict(run=str(run),hashes={'AuthoringPlan.json':sha256(raw).hexdigest()})])))
    rules=root/'Rules.json'
    rules.write_text(json.dumps([
        dict(id='diagnostic-rule',applicability=dict(format=['solidworks.sldprt'],diagnostic=['new_diagnostic'])),
        dict(id='mode-rule',applicability=dict(format=['solidworks.sldprt'],feature_mode=['end_condition=blind'])),
    ]))
    command=[sys.executable,'-B',str(ROOT/'re/automation/AffectedReplay/SelectCases.py'),str(snapshot),'--rules',str(rules),'--submit']
    for index in range(2):
        output=root/(str(index)+'.json')
        process=subprocess.run([*command,'--output',str(output)],capture_output=True,text=True,timeout=120)
        assert process.returncode==0,process.stdout+process.stderr
        result=json.loads(output.read_bytes())
        selected={entry['case']['sample']:entry for entry in result['selection']}
        assert set(selected)=={'solidworks:'+label for label in ('diagnostic_partial','diagnostic_issue','mode_missing','mode_partial')}
        for identity,entry in selected.items():
            axis='diagnostic' if identity.split(':')[1].startswith('diagnostic') else 'feature_mode'
            explanation=next(reason for reason in entry['reasons'][0]['axes'] if reason['axis']==axis)
            assert explanation['basis']=='unknown_selected_conservatively'
            if axis=='feature_mode': assert explanation['missing_options']==['end_condition=blind']
        with Ledger(run/'Store') as ledger:
            jobs=ledger.status()['jobs']
            if index==0: before=jobs
            else: assert before==jobs
            assert all(job['attempts']==1 for job in jobs if job['id'].startswith('capture:'))
    print(json.dumps(dict(unknown_axes_controls=6,known_mismatches_excluded=True,duplicate_requests_suppressed=True,native_recaptures=0)))


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
