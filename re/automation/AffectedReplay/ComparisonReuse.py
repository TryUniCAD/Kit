import json
from hashlib import sha256
from pathlib import Path
import sys

from InferenceInputs import read_json_input
from SemanticComparison import DOCUMENT_BYTES, pinned_bytes
from Records import digest


def CheckingIdentity():
    root=Path(__file__).resolve().parents[3]
    automation=root/'re/automation'
    paths=[path for name in ('interchange','brep','history') for path in (root/'src'/name).rglob('*.py')]
    paths.extend(path for path in (root/'src/interchange').rglob('*') if path.suffix in {'.json','.xz'})
    paths.extend(automation/name for name in ('SemanticComparisonRunner.py','SemanticComparison.py','SemanticGraph.py',
        'SemanticMatching.py','InferenceSession.py','InferenceInputs.py','Records.py','AffectedReplay/ComparisonReuse.py'))
    pins={}
    for path in sorted(paths):
        if path.is_symlink() or path.resolve(strict=True)!=path:
            raise ValueError('redirected comparison implementation')
        pins[path.relative_to(root).as_posix()]=sha256(pinned_bytes(path,sha256(path.read_bytes()).hexdigest(),DOCUMENT_BYTES)).hexdigest()
    return dict(python=sys.version,sources=pins)


def ReuseReport(session, packet, paths, pins, identity, contract):
    if 'previous.result' not in paths:
        return None,None
    previous=packet['inputs']['previous.result']['binding']
    report_binding=packet['inputs']['previous.report']['binding']
    if (not isinstance(previous,dict) or set(previous)!={'dependency'} or
            report_binding!={'dependency':previous['dependency'],'artifact':'semantic-report'}):
        raise ValueError('comparison reuse requires its accepted result and exact report dependency')
    accepted=read_json_input(session,packet['inputs']['previous.result'])
    records=accepted['result']['records']
    descriptor=accepted['output_artifacts']['semantic-report']
    if (accepted['result']['outcome']!='completed' or records['kind']!='semantic.compare'
            or descriptor['sha256']!=pins['previous.report'] or records['report_sha256']!=pins['previous.report']):
        raise ValueError('previous comparison report differs from accepted evidence')
    raw=pinned_bytes(paths['previous.report'],pins['previous.report'],DOCUMENT_BYTES)
    if len(raw)!=descriptor['size_bytes']:
        raise ValueError('previous comparison report size differs')
    report=json.loads(raw)
    if report['execution']['fingerprint']!=records['fingerprint'] or report['status']!=records['status']:
        raise ValueError('previous comparison execution differs from accepted evidence')
    expected=dict(left=pins['first'],right=pins['second'],tolerances=pins['tolerances'])
    if (report.get('checking_identity')!=identity or report.get('reuse_contract')!=contract
            or report['input_sha256']!=expected or records['input_sha256']!=expected):
        return None,None
    return {key:value for key,value in report.items() if key not in {'execution','reuse','checking_identity','reuse_contract'}},pins['previous.result']


LOADED_IDENTITY = CheckingIdentity()
