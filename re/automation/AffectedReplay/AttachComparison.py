import json
from pathlib import Path

from AffectedReplay.AcceptedJob import AcceptedJob
from Ledger import Ledger
from Records import digest


def AttachComparison(store, previous, replacements, revision):
    row, spec, result=AcceptedJob(Path(store),previous)
    if spec['kind']!='semantic.compare' or 'semantic-report' not in result['output_artifacts']:
        raise ValueError('reuse origin must be a completed semantic comparison')
    roles={'first','second','tolerances'}
    if set(spec['inputs']) not in (roles,roles|{'previous.result','previous.report'}):
        raise ValueError('select a semantic comparison with its complete input roster')
    spec=dict(spec)
    dependencies=set(spec['depends_on'])
    if 'previous.result' in spec['inputs']:
        cache_parent=spec['inputs']['previous.result']['dependency']
        data_parents={v['dependency'] for k,v in spec['inputs'].items() if k in roles and isinstance(v,dict)}
        if cache_parent not in data_parents:
            dependencies.discard(cache_parent)
    spec['inputs']={k:v for k,v in spec['inputs'].items() if k in roles}
    target=dict(spec,tool_version=revision)
    target['inputs']={role:dict(value,dependency=replacements.get(value['dependency'],value['dependency']))
                      if isinstance(value,dict) else value for role,value in spec['inputs'].items()}
    target['depends_on']=sorted({replacements.get(name,name) for name in dependencies}|{row['id']})
    target['inputs'].update({'previous.result':{'dependency':row['id']},
                            'previous.report':{'dependency':row['id'],'artifact':'semantic-report'}})
    target['id']='affected-compare:'+digest({key:value for key,value in target.items() if key!='id'})
    with Ledger(store) as ledger:
        ledger.verify_result(row['result'])
        ledger.submit_many([target])
        return ledger.status(target['id'])['jobs'][0]
