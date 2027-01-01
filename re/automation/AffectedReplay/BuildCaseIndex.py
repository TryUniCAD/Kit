from hashlib import sha256
import json
import sqlite3
from zipfile import BadZipFile
from pathlib import Path

from AffectedReplay.CaseEvidence import CaseEvidence
from NativeAcceptance.Records import ReadBytes


def BuildCaseIndex(snapshot):
    cases={}
    errors=[]
    pins={}
    seen=set()
    resolved=[]
    for cohort in reversed(snapshot['cohorts']):
        run=Path(cohort['run'])
        plan_valid=False
        try:
            run=run.resolve(strict=True)
            raw=ReadBytes(run/'AuthoringPlan.json')
            if sha256(raw).hexdigest()!=cohort['hashes']['AuthoringPlan.json']:
                raise ValueError('campaign plan source drift')
            plan=json.loads(raw)
            if not isinstance(plan['samples'],dict):
                raise ValueError('campaign plan requires a sample roster')
            previously_seen=set(seen)
            seen.update(plan['samples'])
            plan_valid=True
            result_bytes=ReadBytes(run/'CatalogueResult.json')
            result=json.loads(result_bytes)
            if result['plan_sha256']!=plan['inputs_sha256']:
                raise ValueError('campaign result belongs to another plan')
            if not isinstance(result['samples'],dict) or set(result['samples'])-set(plan['samples']):
                raise ValueError('campaign result sample roster differs from its plan')
            for missing in set(plan['samples'])-set(result['samples'])-previously_seen:
                errors.append(dict(run=str(run),sample=missing,reason='latest planned sample has no retained outcome'))
            pins[str(run)]=dict(plan=sha256(raw).hexdigest(),result=sha256(result_bytes).hexdigest())
            for identity,history in sorted(result['samples'].items()):
                if identity in previously_seen:
                    continue
                seen.add(identity)
                if history.get('native_rejection'):
                    errors.append(dict(run=str(run),sample=identity,reason=history['native_rejection']))
                    continue
                try:
                    case=CaseEvidence(run,identity,plan['samples'][identity],history,plan.get('mode','unknown'))
                    if history['status']=='read':
                        if case['decoder_state']!='completed':
                            raise ValueError('resolved case requires a completed decoder')
                        resolved.append(case)
                    else:
                        cases.setdefault((case['case_key'],identity),case)
                except (ValueError,OSError,KeyError,TypeError,StopIteration,sqlite3.Error,BadZipFile) as error:
                    errors.append(dict(run=str(run),sample=identity,reason=str(error)))
        except (ValueError,OSError,KeyError,TypeError,sqlite3.Error,BadZipFile) as error:
            errors.append(dict(run=str(run),reason=str(error),history_scope='planned_samples' if plan_valid else 'all_older_history_unknown_roster'))
            if not plan_valid:
                break
    return dict(index_version=1,cases=list(cases.values()),resolved=resolved,sources=pins,parked=errors,
                native_acceptance='not_established',qualification_policy='unchanged')
