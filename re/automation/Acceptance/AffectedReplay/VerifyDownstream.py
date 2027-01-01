import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT),str(ROOT/'src'),str(ROOT/'re/automation')]

from AffectedReplay.AcceptedJob import JobRow
from Ledger import Ledger
from tests.Research.SupervisorClient import FixtureJob


def seed_document(host, root, name, content):
    with Ledger(host.StorePath) as ledger:
        ledger.submit_many([FixtureJob(name,'catalogue.decode')])
        claim=ledger.claim('fixture:document')
        assert claim['job']['id']==name
        work=root/name/'work'
        work.mkdir(parents=True)
        (work/'Document.json').write_bytes(content)
        pin=sha256(content).hexdigest()
        result=dict(receipt=dict(job_id=name),result=dict(outcome='completed',records=dict(status='read'),
            artifacts={'neutral.0':dict(path='Document.json',sha256=pin,size_bytes=len(content))}))
        target=work.parent/'Result.json'
        target.write_text(json.dumps(result))
        ledger.finish(name,claim['lease_token'],'completed',target,'authored decoder output boundary',output_root=work)


def VerifyDownstream(host, root, content, options):
    for name in ('decoder-before','decoder-after'):
        seed_document(host,root,name,content)
    host.SubmitJobs([FixtureJob('dependent-comparison','semantic.compare',
        inputs=dict(first={'dependency':'decoder-before','artifact':'neutral.0'},second='second-document',tolerances='comparison-tolerances'),
        depends_on=['decoder-before'],options=options,lease_seconds=30)])
    host.RunIdle()
    previous=host.ReadJob('dependent-comparison')
    assert previous['state']=='completed'
    selection=root/'AffectedSelection.json'
    selection.write_text(json.dumps(dict(submission=dict(submitted=[dict(source_decoder='decoder-before',job=host.ReadJob('decoder-after'),run=str(host.StorePath.parent))]))))
    roster=root/'ComparisonRoster.json'
    row=dict(store=str(host.StorePath),job=previous)
    roster.write_text(json.dumps([row,row,dict(store=str(root/'Unavailable'),job=previous)]))
    command=[sys.executable,'-B',str(ROOT/'re/automation/AffectedReplay/CompareAffected.py'),str(selection),'--comparisons',str(roster)]
    output=root/'DownstreamRequests.json'
    process=subprocess.run([*command,'--output',str(output)],capture_output=True,text=True,timeout=60)
    assert process.returncode==3,process.stdout+process.stderr
    requests=json.loads(output.read_bytes())
    assert len(requests['submitted'])==1 and len(requests['parked'])==1
    job_id=requests['submitted'][0]['job']['id']
    host.RunIdle()
    result=host.ReadResult(job_id)
    pin=result['output_artifacts']['semantic-report']['sha256']
    report=json.loads((host.StorePath/'objects'/pin[:2]/pin).read_bytes())
    assert report['reuse']['mode']=='reused' and report['reuse']['evaluations']==0
    before=host.ReadJob(job_id)
    process=subprocess.run([*command,'--output',str(root/'RepeatedDownstream.json')],capture_output=True,text=True,timeout=60)
    assert process.returncode==3,process.stdout+process.stderr
    assert host.ReadJob(job_id)==before
    return dict(affected_dependency_rebound=True,unchanged_decoder_document_reused=True,duplicate_requests_suppressed=True,independent_bad_roster_parked=True)
