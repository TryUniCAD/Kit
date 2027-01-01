import json
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT),str(ROOT/'src'),str(ROOT/'re/automation')]

from interchange.serialization.JsonCodec import DumpJson
from tests.Research.Archives.Comparison.SemanticRunnerTests import PrepareWorker, SubmitCompare
from tests.Research.Archives.Comparison.SemanticDocuments import MakeDocument, ChangeSemantic
from tests.Research.SupervisorClient import FixtureJob
from Ledger import Ledger
from VerifyDownstream import VerifyDownstream


def report(host,job):
    result=host.ReadResult(job)
    pin=result['output_artifacts']['semantic-report']['sha256']
    return json.loads((host.StorePath/'objects'/pin[:2]/pin).read_bytes())


def semantic(value):
    return {k:v for k,v in value.items() if k not in {'execution','reuse','checking_identity','reuse_contract'}}



def stale_checking_evidence(host, root, prior):
    report_value=json.loads(json.dumps(prior))
    report_value['checking_identity']['python']='older-checker-fixture'
    original=host.ReadResult('comparison')
    with Ledger(host.StorePath) as ledger:
        spec=json.loads(ledger.db.execute("SELECT definition FROM jobs WHERE id='comparison'").fetchone()[0])
        spec['id']='old-checker'
        ledger.submit_many([spec])
        claim=ledger.claim('fixture:old-checker')
        assert claim['job']['id']=='old-checker'
        report_value['execution']['fingerprint']=claim['fingerprint']
        work=root/'OldChecker'/'work'
        work.mkdir(parents=True)
        raw=json.dumps(report_value).encode()
        (work/'Report.json').write_bytes(raw)
        pin=sha256(raw).hexdigest()
        records=dict(original['result']['records'],fingerprint=claim['fingerprint'],report_sha256=pin,report_size_bytes=len(raw))
        result=dict(receipt=dict(job_id='old-checker'),result=dict(outcome='completed',records=records,
            artifacts={'semantic-report':dict(path='Report.json',sha256=pin,size_bytes=len(raw))}))
        target=work.parent/'Result.json'
        target.write_text(json.dumps(result))
        ledger.finish('old-checker',claim['lease_token'],'completed',target,'authored obsolete checker evidence',output_root=work)


def main(root):
    host=PrepareWorker(root)
    content=DumpJson(MakeDocument()).encode()
    started=perf_counter()
    SubmitCompare(host,content,content)
    before=report(host,'comparison')
    baseline_seconds=perf_counter()-started
    options=dict(scope='authored-comparison',first_geometry_unit='mm',second_geometry_unit='mm',max_candidates=20000)
    inputs=dict(first='first-document',second='second-document',tolerances='comparison-tolerances')
    reused_inputs=dict(inputs,**{'previous.result':{'dependency':'comparison'},'previous.report':{'dependency':'comparison','artifact':'semantic-report'}})
    host.SubmitJobs([FixtureJob('reuse','semantic.compare',inputs=reused_inputs,depends_on=['comparison'],options=options,tool_version='tool@2',lease_seconds=30),
                     FixtureJob('uncached','semantic.compare',inputs=inputs,options=options,tool_version='tool@2',lease_seconds=30)])
    host.RunIdle()
    reused=report(host,'reuse')
    uncached=report(host,'uncached')
    assert reused['reuse']['mode']=='reused' and reused['reuse']['evaluations']==0
    assert uncached['reuse']['mode']=='fresh' and uncached['reuse']['evaluations']==1
    assert semantic(before)==semantic(reused)==semantic(uncached)
    assert reused['execution']['fingerprint']!=before['execution']['fingerprint']
    for name in ('dependency','relation','expression_dependency'):
        host.BindBytes('changed-'+name,DumpJson(ChangeSemantic(MakeDocument(),name)).encode())
        host.SubmitJobs([FixtureJob('changed-'+name,'semantic.compare',inputs=dict(reused_inputs,second='changed-'+name),
                                   depends_on=['comparison'],options=options,lease_seconds=30)])
    host.SubmitJobs([FixtureJob('budget','semantic.compare',inputs=reused_inputs,depends_on=['comparison'],
                               options=dict(options,max_candidates=10000),lease_seconds=30)])
    host.RunIdle()
    for name in ('changed-dependency','changed-relation','changed-expression_dependency','budget'):
        actual=report(host,name)
        assert actual['reuse']['mode']=='fresh' and actual['reuse']['evaluations']==1
    stale_checking_evidence(host,root,before)
    host.SubmitJobs([FixtureJob('checker-change','semantic.compare',
        inputs=dict(inputs,**{'previous.result':{'dependency':'old-checker'},'previous.report':{'dependency':'old-checker','artifact':'semantic-report'}}),
        depends_on=['old-checker'],options=options,lease_seconds=30)])
    host.RunIdle()
    assert report(host,'checker-change')['reuse']['mode']=='fresh'
    prior=host.ReadJob('reuse')
    host.SubmitJobs([FixtureJob('reuse','semantic.compare',inputs=reused_inputs,depends_on=['comparison'],options=options,tool_version='tool@2',lease_seconds=30)])
    assert host.ReadJob('reuse')==prior
    downstream=VerifyDownstream(host,root,content,options)
    print(json.dumps(dict(downstream=downstream,baseline_wall_seconds=baseline_seconds,fresh=uncached['reuse'],reused=reused['reuse'],
                         unchanged_full_document_parity=True,changed_relationships_recomputed=3,obsolete_checking_identity_recomputed=True,duplicate_executions=0)))


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
