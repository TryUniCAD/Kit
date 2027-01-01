from pathlib import Path
import sqlite3
from zipfile import BadZipFile

from AffectedReplay.CaseEvidence import CaseEvidence
from Ledger import Ledger
from Records import digest


def SubmitSelected(selection, revision):
    receipts=[]
    parked=[]
    for entry in selection:
        case=entry['case']
        try:
            evidence=CaseEvidence(case['run'],case['sample'],case['sample_definition'],dict(jobs=[case['capture'],case['decoder']],status=case['status'],native_verified=case['qualification']['native_verified_recorded']),case['mode'])
            if evidence['case_key']!=case['case_key'] or evidence['source_sha256']!=case['source_sha256']:
                raise ValueError('native source changed before replay submission')
            with Ledger(Path(case['run'])/'Store') as ledger:
                original=case['definition']
                current=ledger.db.execute('SELECT * FROM jobs WHERE id=?',(original['id'],)).fetchone()
                if current is None or any(current[k]!=case['decoder'][k] for k in ('generation','fingerprint','receipt','result')):
                    raise ValueError('decoder provenance changed before selection submission')
                native=ledger.db.execute('SELECT state,result,receipt FROM jobs WHERE id=?',(case['capture']['id'],)).fetchone()
                if native is None or native['state']!='completed' or any(native[k]!=case['capture'][k] for k in ('result','receipt')):
                    raise ValueError('native capture changed before replay submission')
                ledger.verify_result(native['result'])
                target=dict(original,tool_version=revision)
                if original['tool_version']!=revision:
                    target['id']='affected-replay:'+digest({key:value for key,value in target.items() if key!='id'})
                ledger.submit_many([target])
                receipts.append(dict(job=ledger.status(target['id'])['jobs'][0],case_key=case['case_key'],
                                     reasons=entry['reasons'],run=case['run'],source_decoder=original['id']))
        except (ValueError,OSError,KeyError,TypeError,sqlite3.Error,BadZipFile) as error:
            parked.append(dict(case_key=case['case_key'],reason=str(error)))
    return dict(submitted=receipts,parked=parked,native_captures_requested=0)
