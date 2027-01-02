import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'re/automation'))

from InferenceGrid.CatalogueBatch import SubmitCatalogue
from InferenceGrid.CatalogueRunPlan import BuildRunPlan
from InferenceGrid.FeatureRoutes import FeatureRecipes
from Ledger import Ledger


def main(directory, mode):
    revision = subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
    identities = ['family:extrude:boss-base-extrude','family:extrude:cut-extrude','api:adsk.fusion.ExtrudeFeature']
    families = {name:dict(dependencies=[],parent=None) for name in ('boss','cut','fusion')}
    features = {identity:dict(plan_id=identity,family=family,dependencies=['boss'] if family=='cut' else [],
                             route=dict(scope=FeatureRecipes[identity].Scope))
                for identity,family in zip(identities, families)}
    plan = BuildRunPlan({'fixture':dict(catalogue_sha256='0'*64,features=features,families=families)},revision)
    store=directory/'Store'
    with Ledger(store,create=True):
        pass
    submissions,failures=SubmitCatalogue(directory,plan,store,revision)
    assert not failures
    assert plan['scope_dependencies']['p04-through-all-body-selection']==['p03-blind-boss.solidworks']
    independent='p03-blind-boss.fusion'
    blocked='p03-blind-boss.solidworks'
    with Ledger(store) as ledger:
        identities_before={job['id']:job for receipt in submissions.values() for job in receipt['jobs']}
        blocked_id=submissions[blocked]['assessment_job']
        count=0
        while True:
            claim=ledger.claim('fixture:scope')
            if claim['job'] is None:
                current = ledger.status(blocked_id)['jobs'][0]
                if mode == 'exhausted' and current['state'] == 'queued':
                    time.sleep(1.1)
                    continue
                break
            job=claim['job']
            outcome=('retry' if mode=='exhausted' else 'waiting_evidence') if job['id']==blocked_id else 'completed'
            result=directory/'Result.json'
            result.write_text(json.dumps(dict(receipt=dict(job_id=job['id']),result=dict(outcome=outcome,records=dict(fixture='scope scheduling only')))))
            ledger.finish(job['id'],claim['lease_token'],outcome,result,'bounded process fixture')
            count+=1
        status={job['id']:job for job in ledger.status()['jobs']}
        assert status[blocked_id]['state']==('failed' if mode=='exhausted' else 'waiting_evidence')
        assert all(status[job['id']]['state']=='completed' for job in submissions[independent]['jobs'])
        child_id=submissions['p04-through-all-body-selection']['assessment_job']
        assert status[child_id]['state']=='waiting_evidence' and status[child_id]['attempts']==0
        assert status[blocked_id]['attempts']==(3 if mode=='exhausted' else 1)
        assert len(status)==len(identities_before)
    receipts = {path: path.read_bytes() for path in directory.glob('Submission*.json')}
    repeated_directory = directory / 'RepeatedSubmission'
    repeated_directory.mkdir()
    repeated, failures = SubmitCatalogue(repeated_directory, plan, store, revision)
    assert not failures and repeated.keys() == submissions.keys()
    assert {path: path.read_bytes() for path in receipts} == receipts
    with Ledger(store) as ledger:
        assert {job['id']:job for job in ledger.status()['jobs']} == status
    print(json.dumps(dict(independent_jobs_completed=len(submissions[independent]['jobs']),blocked_dependents_untouched=True,attempts_preserved=True,claims=count)))


if __name__=='__main__':
    main(Path(sys.argv[1]), sys.argv[2])
