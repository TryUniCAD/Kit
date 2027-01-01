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
        try:
            run=run.resolve(strict=True)
            raw=ReadBytes(run/'AuthoringPlan.json')
            if sha256(raw).hexdigest()!=cohort['hashes']['AuthoringPlan.json']:
                raise ValueError('campaign plan source drift')
            plan=json.loads(raw)
            result_bytes=ReadBytes(run/'CatalogueResult.json')
            result=json.loads(result_bytes)
            if result['plan_sha256']!=plan['inputs_sha256']:
                raise ValueError('campaign result belongs to another plan')
            pins[str(run)]=dict(plan=sha256(raw).hexdigest(),result=sha256(result_bytes).hexdigest())
            for identity,history in sorted(result['samples'].items()):
                if identity in seen:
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
            errors.append(dict(run=str(run),reason=str(error)))
    return dict(index_version=1,cases=list(cases.values()),resolved=resolved,sources=pins,parked=errors,
                native_acceptance='not_established',qualification_policy='unchanged')
