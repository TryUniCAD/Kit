# SPDX-License-Identifier: MIT
"""Queue experiments for waiting gaps, capture them with a stand-in for SOLIDWORKS, and interfere with every step."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
from CheckGapProgress import command, write
from GapProgress import gap_identity, inputs
from Records import digest
import ExperimentQueue
import GapIntake


def require(value, message):
    if not value:
        raise AssertionError(message)


def read(path):
    return json.loads(Path(path).read_bytes())


def worker(folder):
    """Stand in for the decision worker: wait without returned saves, finish with them."""
    folder, index = Path(folder), int(os.environ['GAP_INDEX'])
    selection, ranking, given = read(os.environ['GAP_SELECTION']), read(os.environ['GAP_RANKING']), os.environ['GAP_RETURNED']
    decision, job = selection['decisions'][index], os.environ['GAP_JOB']
    basis = gap_identity(decision, ranking, selection['experiments'], worker=os.environ['GAP_WORKER'], rerun=os.environ['GAP_RERUN'] or None,
                         returned=os.environ['GAP_RETURNED_PIN'] or None)
    require(not given or os.environ['GAP_RETURNED_PIN'] == digest([sha256(Path(given).read_bytes()).hexdigest(), GapIntake.retained(json.loads(os.environ['GAP_COMMAND']), Path(given))]),
            'the returned pin does not name the returned saves')
    require(job == 'gap-' + digest(basis), 'the job identity does not name the returned saves')
    with (folder / 'runs.txt').open('a', encoding='utf-8') as log:
        log.write(json.dumps([decision['gap'], [row['id'] for row in read(given)['roster']] if given else None]) + '\n')
    path = Path(os.environ['GAP_RESULT']).with_name('Decision.json')
    decision_report = read(folder / 'Reports.json')[decision['gap']]
    write(path, decision_report)
    completed = given or decision_report['status'] in ('draft', 'request')
    write(os.environ['GAP_RESULT'], {'job': job, 'outcome': 'completed' if completed else 'waiting_evidence', 'reason': 'stand-in decision',
                                     'evidence': [{'path': str(path), 'sha256': sha256(path.read_bytes()).hexdigest()}]})


def paired_transport(folder, scope, db, registry, validate):
    """Supply the queue envelope on branches with only the original registry batch API."""
    plans, sources = {}, {}
    for path in requests(folder):
        request = read(path)
        key = 'experiment-' + path.stem[:24]
        require(path.stem == request['id'] == digest({k:v for k,v in request.items() if k != 'id'})
                and request['capture_tools'] == scope['tools'] and request['capture_authorized'] is False,
                'invalid queue request')
        cases = {}
        for experiment in request['experiments']:
            for role in ('training', 'reserved'):
                case = experiment[role]['case']
                require(case['recipe'] == experiment['recipe']
                        and registry.Digest(validate(case)) == experiment[role]['case_sha256'], 'case drift')
                cases[case['recipe'] + '-' + role] = case
        require(len(cases) == request['planned_captures'] == 2 and key not in plans, 'expected a distinct pair')
        plans[key], sources[key] = dict(cases=cases), path
    require(len(plans) == 2, 'expected two independent requests')
    batches = []
    while rows := registry.Next(db, scope, plans, registry.Orphans(db, scope)):
        batches.append([row[1] for row in rows])
        registry.Capture(db, scope, rows)
    reports = scope['output'] / 'Experiments'
    reports.mkdir(exist_ok=True)
    for key, plan in plans.items():
        roles = {}
        for role, case in plan['cases'].items():
            receipt = scope['output'] / 'Captures' / key / (role + '.json')
            charge = db.execute('select status, request from charge where recipe=? and role=?', (key, role)).fetchone()
            require(charge == ('reported', registry.Digest(case)), 'paired case did not settle')
            roles[role] = dict(outcome='reported', case_sha256=registry.Digest(validate(case)),
                               receipt_sha256=sha256(receipt.read_bytes()).hexdigest())
        target = reports / sources[key].name
        result = dict(state='captured', request=sources[key].stem, capture_tools=scope['tools'], roles=roles)
        if target.exists():
            require(read(target) == result, 'settled receipts changed during restart')
        else:
            write(target, result)
    return batches


def registry(folder, budget, paired=False):
    """Run the real registry intake, charge ledger and receipts of one checkout. Only the native batch is replaced."""
    import RegistryQualification as R
    import CaptureTools.Catalogue.SolidWorks.RunSolidBatch as native
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    folder = Path(folder)

    def batch(cases, directory, host, **_):
        reports = []
        for number, case in enumerate(cases):
            full = ValidateSolid(case)
            place = directory / f'Case{number}' / case['recipe']
            place.mkdir(parents=True)
            program, archives = full['options']['program'], []
            for save in ['baseline-a', 'baseline-b', *(f"edit-{e['parameter']}-{e['value']:.17g}" for e in program['edits']), *(v['name'] for v in program['variants'])]:
                path = place / f"{case['recipe']}-solidworks-{save}.SLDPRT"
                raw = f'synthetic {R.Digest(full)} {save}'.encode()
                path.write_bytes(raw)
                archives.append({'file': path.name, 'path': str(path), 'sha256': sha256(raw).hexdigest(), 'size_bytes': len(raw), 'save_errors': 0, 'save_warnings': 0})
            measured = {'errors': [], 'exact_application_build': 'synthetic', 'configured_case': full, 'saves': archives}
            write(place / 'measurements.json', measured)
            pin = sha256((place / 'measurements.json').read_bytes()).hexdigest()
            reports.append({'case': full, 'archives': archives, 'measurements': measured, 'receipt': {'errors': 0, 'measurement_receipt_sha256': pin}})
        return reports

    native.RunSolidBatch, R.Check = batch, lambda scope: None
    (folder / 'guard').mkdir(exist_ok=True)
    settings = {'batch': 3}
    if budget:
        settings['experiments'] = {'queue': str(folder / 'queue'), 'budget': budget}
    scope = {'settings': settings, 'output': folder / 'registry', 'guard_path': folder / 'guard/Guard.json', 'host': {}, 'budget': 100,
             'revision': 'synthetic', 'tools': R.Tools(), 'preflight_held': {}}
    (folder / 'registry').mkdir(exist_ok=True)
    db, batches = R.Ledger(scope), []
    if paired:
        mode = 'experiment intake' if hasattr(R, 'Experiments') else 'synthetic envelope with registry ledger'
        write(folder / 'RegistryMode.json', {'mode': mode})
    if paired and not hasattr(R, 'Experiments'):
        scope['budget'] = budget
        batches = paired_transport(folder, scope, db, R, ValidateSolid)
        print(json.dumps({'batches': batches, 'charges': db.execute('select count(*) from charge').fetchone()[0]}))
        db.close()
        return
    while True:
        requests, held = R.Experiments(scope), R.Orphans(db, scope)
        rows = R.NextExperiments(db, scope, requests, held)
        R.ReportExperiments(scope, requests, held)
        R.ReportWithdrawn(db, scope, requests)
        if not rows:
            break
        # a request withdrawn while the registry waits for memory must not start
        asked, away = folder / 'queue/Requests', folder / 'queue/Away'
        asked.rename(away)
        try:
            unwanted = R.UnwantedExperiments(scope, rows, requests)
        finally:
            away.rename(asked)
        require(unwanted == {name for name, _, _ in rows}, 'a withdrawn batch was still wanted')
        require(not R.UnwantedExperiments(scope, rows, requests), 'a restored batch was rejected')
        batches.append([row[1] for row in rows])
        R.Capture(db, scope, rows, requests)
    print(json.dumps({'batches': batches, 'charges': db.execute('select count(*) from charge').fetchone()[0]}))
    db.close()


def report(gap, candidates, missing, fits=(('moA_c',), ('moB_c',))):
    controls = [{'recipe': recipe, 'status': 'request' if lacks else 'complete', 'missing': lacks, 'retained_saves': ['baseline-a', 'baseline-b']}
                for recipe, lacks in zip(candidates, missing, strict=True)]
    return {'gap': gap, 'decision': 'design_decision', 'status': 'unresolved',
            'finding': {'candidates': candidates, 'controls': controls, 'records': [{'recipes': [candidates[0]], 'value': None}],
                        'selector': {'kind': 'class_presence', 'classes': {name: {} for name in fits[0]}, 'equally_good': [list(f) for f in fits[1:]], 'proven': False}}}


BOTH = ['one driving edit', 'unit change']
UNNAMED = report('4' * 16, ['curve-helix', 'curve-spiral'], [BOTH, BOTH])
UNNAMED['finding']['selector'] = {'kind': 'class_tag', 'offset_after_name': 9, 'reader_field': None, 'values': {}, 'proven': False}
UNNAMED['finding']['records'] = [{'recipes': [], 'value': 'moForeign_c'}]
REPORTS = [report('1' * 16, ['curve-helix', 'curve-spiral'], [BOTH, BOTH]), report('2' * 16, ['chamfer-vertex', 'chamfer-distance-distance'], [[], BOTH]),
           report('3' * 16, ['curve-helix', 'curve-spiral'], [[], []]), UNNAMED, report('5' * 16, ['parabola-focus-7', 'curve-helix'], [BOTH, []])]


def fixture(root, args, budget=8, revision='a' * 40, reports=REPORTS, **changes):
    root.mkdir(parents=True, exist_ok=True)
    write(root / 'Reports.json', {r['gap']: r for r in reports})
    write(root / 'Reserved.json', ['parabola-focus-7'])
    common = [{'gap': r['gap'], 'stage': 'undecoded_feature', 'reason': 'synthetic', 'owner': r.get('owner', {}), 'files': 1, 'designs': 1, 'blocked': [],
               'usable_sources': [digest(r['gap'])]} for r in reports]
    write(root / 'Ranking.json', {'schema_version': 1, 'capture_authorized': False, 'reader_revision': revision, 'rule_sha256': 'b' * 64, 'parts': {},
                                  'ranked': [dict(row, sources={row['usable_sources'][0]: {}}) for row in common]})
    write(root / 'Selection.json', {'schema_version': 1, 'capture_authorized': False, 'experiments': {}, 'batches': {},
                                    'exposure': dict(status='complete', tokens=[], capture_authorized=False,
                                                     baseline=digest('synthetic baseline'), snapshot_sha256=digest('synthetic snapshot')),
                                    'ranking_sha256': sha256((root / 'Ranking.json').read_bytes()).hexdigest(),
                                    'decisions': [dict(row, sources=row['usable_sources'], decision='design_decision', next='decide', capture_authorized=False)
                                                  for row in common]})
    config = {'selection': str(root / 'Selection.json'), 'ranking': str(root / 'Ranking.json'), 'store': str(root / 'store'),
              'stop_marker': str(root / 'Stop.json'), 'timeout_seconds': 60,
              'workers': {'design_decision': [sys.executable, '-B', str(Path(__file__).resolve()), '--worker', str(root)]}}
    if budget is not None:
        config['experiments'] = dict({'enabled': True, 'queue': str(root / 'queue'), 'capture_budget': budget, 'reserved': str(root / 'Reserved.json'),
                                      'registry': {'root': str(args.registry_root), 'revision': args.registry_revision, 'output': str(root / 'registry')}}, **changes)
    if any(row['decision'] != 'design_decision' for row in reports):
        selection = read(root / 'Selection.json')
        command = config['workers'].pop('design_decision')
        for decision, result in zip(selection['decisions'], reports, strict=True):
            decision['decision'] = result['decision']
            if result['decision'] == 'incomplete_controls':
                decision['recipe'] = result['finding']['recipe']
            config['workers'][result['decision']] = command
        write(root / 'Selection.json', selection)
    write(root / 'Gap.json', config)
    return root / 'Gap.json'


def drain(config, limit=12):
    for _ in range(limit):
        value = command(config, 'wake')
        if not value['next_action']:
            return value
    raise AssertionError('the queue did not drain')


def queue(root):
    return {row['gap'][0]: row for row in read(root / 'queue/Queue.json')['gaps']}


def requests(root):
    return sorted((root / 'queue/Requests').glob('*.json'))


def runs(root):
    return [json.loads(line) for line in (root / 'runs.txt').read_text(encoding='utf-8').splitlines()]


def capture(root, args, budget=8):
    environment = dict(os.environ, PYTHONUTF8='1', CHECK_REGISTRY=str(args.registry_root))
    result = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()), '--registry', str(root), str(budget),
                             *(['--paired'] if args.outstanding_only else [])], capture_output=True, text=True,
                            timeout=120, env=environment)
    require(result.returncode == 0, 'registry intake failed: ' + result.stderr[-1500:])
    return json.loads(result.stdout.splitlines()[-1])


def killed(config, root, stage, before=()):
    folder = root / ('stop-' + stage)
    folder.mkdir()
    for name in ('claim', 'started', 'result', 'settlement', *before):
        (folder / (name + '.continue')).touch()
    process, end = command(config, 'wake', folder, wait=False), time.monotonic() + 60
    while not (folder / stage).exists():
        require(process.poll() is None and time.monotonic() < end, 'the wake did not reach ' + stage)
        time.sleep(.05)
    process.kill()
    process.communicate(timeout=10)


def hold(path, seconds):
    """Open a file as a Windows program that shares nothing does."""
    create = ctypes.WinDLL('kernel32', use_last_error=True).CreateFileW
    create.restype, create.argtypes = ctypes.c_void_p, [ctypes.c_wchar_p, *[ctypes.c_uint32] * 2, ctypes.c_void_p, *[ctypes.c_uint32] * 2, ctypes.c_void_p]
    handle = create(str(path), 0x80000000, 0, None, 3, 0, None)
    require(handle != ctypes.c_void_p(-1).value, 'the check could not hold ' + str(path))
    def release():
        time.sleep(seconds)
        ctypes.WinDLL('kernel32').CloseHandle(ctypes.c_void_p(handle))
    thread = threading.Thread(target=release)
    thread.start()
    return thread


def switched_off(base, args):
    few = REPORTS[:2]
    for config in (fixture(base / 'absent', args, None, reports=few), fixture(base / 'disabled', args, enabled=False, reports=few)):
        value = drain(config)
        require(value['counts_by_state'] == {'waiting_evidence': 2} and not (config.parent / 'queue').exists(), 'a disabled queue did something')
    config = base / 'absent/Gap.json'
    known = read(fixture(base / 'invalid', args, reports=few))
    for change in ({'capture_budget': 0}, {'capture_budget': None}, {'capture_budget': True}, {'queue': 'relative'}):
        write(config, dict(known, experiments=dict(known['experiments'], **change)))
        try:
            inputs(config)
        except ValueError:
            continue
        raise AssertionError(f'accepted the settings {change}')
    require(capture(base / 'absent', args, 0) == {'batches': [], 'charges': 0}, 'a registry without experiment settings captured')
    return 'nothing is queued or captured without the switch, and a queue without a capture budget is refused'


def over_budget(base, args):
    root = base / 'poor'
    drain(fixture(root, args, 3, reports=REPORTS[:1]))
    drain(root / 'Gap.json')
    require(queue(root)['1']['state'] == 'over_budget' and not requests(root), 'the budget was passed')
    return 'over budget: ' + queue(root)['1']['reason']


def exposure_routes(base, args):
    root = base / 'exposure'
    reports = [dict(gap=k*16, decision='incomplete_controls', status='request', summary='need controls',
                    finding=dict(recipe='move-body', status='request', missing=BOTH), capture_authorized=False)
               for k in ('8', '9')]
    config = fixture(root, args, 8, reports=reports)
    drain(config)
    original = [read(path) for path in requests(root)]
    require(len(original) == 2, 'distinct gaps did not receive two requests')
    used = [{token for control in ExperimentQueue.request_controls(request) for token in control['tokens']}
            for request in original]
    require(used[0] and used[1] and used[0].isdisjoint(used[1]), 'two roots shared a baseline, edit or variant')
    selection = read(root / 'Selection.json')
    selection['exposure']['tokens'] = sorted(used[0])
    write(root / 'Selection.json', selection)
    drain(config)
    require([path.stem for path in requests(root)] == [original[1]['id']], 'exposure did not isolate the affected request')
    drain(config)
    require(queue(root)[original[0]['gap'][0]]['state'] == 'withdrawal_held' and len(requests(root)) == 1,
            'an unsettled request was repeated')
    status = root / 'registry/Experiments' / (original[0]['id'] + '.json')
    status.parent.mkdir(parents=True, exist_ok=True)
    write(status, dict(request=original[0]['id'], state='withdrawn', charged=0))
    drain(config)
    fresh = [read(path) for path in requests(root) if path.stem != original[1]['id']]
    require(len(fresh) == 1 and fresh[0]['root'] == original[0]['root']
            and all((used[0] | used[1]).isdisjoint(row['tokens']) for row in ExperimentQueue.request_controls(fresh[0])),
            'replacement reused exposed or previously reserved controls')
    selection.pop('exposure')
    write(root / 'Selection.json', selection)
    drain(config)
    require(not requests(root), 'missing exposure history left work eligible')
    return 'same-recipe gaps reserve disjoint controls and a changed exposure withdraws only the affected request'


def pinned_inserts(base, args):
    root = base / 'inserts'
    from DecisionWorker import documented, typed_insert
    api = documented()
    call = typed_insert(dict(native_type='CosmeticThread'), api)
    reports = [dict(gap=letter*16, decision='missing_primitive', status='unresolved', summary='need a save',
                    owner=dict(native_type=kind), finding=dict(existing_calls=dict(call, owner=interface)),
                    capture_authorized=False)
               for letter, kind, interface in [('a', 'CosmeticThread', 'IFeatureManager'),
                                                ('b', 'CosmeticThread', 'IModelDoc2'),
                                                ('c', 'RefCurve', 'IFeatureManager')]]
    emboss = typed_insert(dict(native_type='Emboss'), api)
    reports.extend(dict(gap=letter*16, decision='missing_primitive', status='unresolved', summary='need a save',
                        owner=dict(native_type='Emboss'), finding=dict(existing_calls=evidence),
                        capture_authorized=False)
                   for letter, evidence in [('d', emboss), ('e', dict(emboss, insert_sha256='0'*64))])
    config = fixture(root, args, reports=reports)
    write(root / 'Reserved.json', ['cosmetic-thread-blind', 'wrap-emboss'])
    drain(config)
    rows = queue(root)
    require(rows['a']['state'] == 'refused' and 'cosmetic-thread-blind is reserved' in rows['a']['reason']
            and rows['d']['state'] == 'refused' and 'wrap-emboss is reserved' in rows['d']['reason']
            and all(rows[key]['state'] == 'needs_builder' for key in 'bce') and not requests(root),
            'an automatic insert escaped reservations or lacked an exact typed match')
    return 'the pinned insert was identified before reservations and conflicting calls remained held'


def outstanding(base, args):
    root = base / 'outstanding'
    reports = [
        dict(gap='6'*16, decision='incomplete_controls', status='request', summary='need controls',
             finding=dict(recipe='move-body', status='request', missing=BOTH), capture_authorized=False),
        dict(gap='7'*16, decision='missing_primitive', status='draft', summary='need a builder',
             finding=dict(draft={}), capture_authorized=False),
    ]
    config = fixture(root, args, 3, reports=reports)
    selection_path = root / 'Selection.json'
    selection = read(selection_path)
    write(selection_path, dict(selection, exposure=dict(status='held', reason='history unavailable')))
    drain(config)
    require(not requests(root) and all(row['state'] == 'exposure_held' for row in queue(root).values()),
            'held history admitted a request')
    write(selection_path, selection)
    drain(config)
    initial = queue(root)
    require(initial['6']['state'] == 'queued' and initial['7']['state'] == 'needs_builder',
            'completed worker reports were lost or an unassigned draft was captured')
    original = initial['6']['request']
    cfg = read(config)
    routes = cfg['experiments']['primitive_routes'] = {item['root']: 'shell' for item in initial.values()}
    write(config, cfg)
    drain(config)
    require(queue(root)['7']['state'] == 'over_budget' and len(requests(root)) == 1,
            'a single remaining charge admitted half of a training and reserved pair')
    cfg['experiments']['capture_budget'] = 4
    write(config, cfg)
    drain(config)
    planned = queue(root)
    require(planned['6']['request'] == original and planned['7']['state'] == 'queued'
            and len(requests(root)) == 2, 'unused assignment duplicated a control request or blocked a draft')
    require(capture(root, args, 4)['charges'] == 4, 'expected exactly two training and two reserved cases')
    drain(config)
    expected = {'6'*16: 'move-body', '7'*16: 'shell'}
    visits = [(gap, saves) for gap, saves in runs(root) if saves is not None]
    require(len(visits) == 2 and {gap for gap, _ in visits} == set(expected), 'a return skipped or repeated a gap')
    for gap, saves in visits:
        row = planned[gap[0]]
        request = read(root / 'queue/Requests' / (row['request'] + '.json'))
        experiment, = request['experiments']
        returned = read(root / 'queue/Returned' / (row['root'][:24] + '.json'))
        require(returned['gap'] == gap and returned['root'] == row['root'] and returned['request'] == request['id']
                and returned['training_only'] is True and returned['qualification'] is False,
                'the return did not belong to its original gap')
        require(experiment['training']['case_sha256'] != experiment['reserved']['case_sha256']
                and set(experiment['training']['tokens']).isdisjoint(experiment['reserved']['tokens']),
                'a training case or edited control was reserved again')
        wanted = [expected[gap] + '-training:' + item['save'] for item in experiment['training']['saves']]
        require(saves == wanted and saves, 'partial, reserved or unrelated saves reached a gap')
    del routes[initial['6']['root']]
    write(config, cfg)
    drain(config)
    require(len(runs(root)) == 4 and capture(root, args, 4) == {'batches': [], 'charges': 4}
            and all(row['state'] == 'returned' for row in queue(root).values()), 'restart repeated a settled route')
    routes[initial['7']['root']] = 'move-body'
    write(config, cfg)
    require(set(ExperimentQueue.returned(cfg)) == {initial['6']['root']}, 'obsolete draft assignment retained its return')
    return 'completed control and primitive requests returned only their own training cases and spent four charges once'


def withdrawn(base, args):
    root = base / 'withdrawn'
    drain(fixture(root, args, 4, reports=REPORTS[:1]))
    require(capture(root, args, 3)['charges'] == 0, 'the registry passed its experiment budget')

    def replace(revision):
        """The registry may have started the old request, so nothing new fits until it reports."""
        old = requests(root)[0].stem
        drain(fixture(root, args, 4, revision=revision, reports=REPORTS[:1]))
        require(queue(root)['1']['state'] == 'over_budget' and not requests(root), 'a request that can still run gave its budget away')
        capture(root, args)
        drain(root / 'Gap.json')
        return read(root / 'registry/Experiments' / (old + '.json'))
    told = replace('d' * 40)
    require(told['state'] == 'withdrawn' and told['charged'] == 0 and len(requests(root)) == 1, 'an unused budget was not given back')
    require(capture(root, args)['charges'] == 4, 'the new request was not captured')
    told = replace('e' * 40)
    require(told['charged'] == 4 and not requests(root) and queue(root)['1']['state'] == 'over_budget', 'the budget was spent twice')
    return 'a withdrawn request kept its full budget until the registry reported its charges, and spent cases stayed spent'


def interrupted(base, args):
    root = base / 'killed'
    config = fixture(root, args, reports=REPORTS[:1])
    killed(config, root, 'design')
    require(not requests(root), 'a request appeared before it was complete')
    killed(config, root, 'request', ['design'])
    require(len(requests(root)) == 1 and not (root / 'queue/Queue.json').exists(), 'the second kill came at another moment')
    first = requests(root)[0].read_bytes()
    drain(config)
    require(len(requests(root)) == 1 and requests(root)[0].read_bytes() == first and len(runs(root)) == 1, 'a kill changed or repeated the request')
    requests(root)[0].unlink()
    (root / 'queue/Queue.json').unlink()
    drain(config)
    require(requests(root)[0].read_bytes() == first, 'the same gap state gave other bytes')
    return 'two kills left one request, and a request made again from the same state is byte-identical'


def outdated(base, args):
    for label, change in {'another reader': {'revision': 'd' * 40}, 'other evidence': {'reports': [report('1' * 16, ['curve-helix', 'curve-spiral'], [['unit change'], BOTH])]}}.items():
        folder = base / ('stale-' + label.split()[1])
        config = fixture(folder, args, reports=REPORTS[:1])
        drain(config)
        old = requests(folder)[0].stem
        fixture(folder, args, **dict({'reports': REPORTS[:1]}, **change))
        if 'reports' in change:
            shutil.rmtree(folder / 'store')
        drain(config)
        require(requests(folder)[0].stem != old and [p.stem for p in (folder / 'queue/Stale').glob('*.json')] == [old] and len(requests(folder)) == 1, label + ' kept the old request')
    write(folder / 'Reserved.json', ['parabola-focus-7', 'curve-spiral'])
    drain(config)
    require(not requests(folder) and 'curve-spiral is reserved' in queue(folder)['1']['reason'], 'a new reservation kept the old request')
    return 'another reader, other evidence and a new reservation each withdrew the old request'


# a stable receipt alone cannot establish that the referenced training evidence survived
def CheckWakeFiles(Config, Archive, Receipt, Opened):
    Before = ExperimentQueue.signal(Config)
    for Target in (Archive, Archive.with_name("measurements.json")):
        Original = Target.read_bytes()
        Target.write_bytes(Original + b" ")
        Changed = ExperimentQueue.signal(Config)
        require(Changed != Before, f"edited {Target.name} did not wake the supervisor")
        Target.unlink()
        Missing = ExperimentQueue.signal(Config)
        require(Missing not in (Before, Changed), f"missing {Target.name} did not wake the supervisor")
        Target.write_bytes(Original)
        Before = ExperimentQueue.signal(Config)
        require(Before != Missing and ExperimentQueue.signal(Config) == Before, "restored evidence failed to settle")
    ReservedPath = Path(Config["experiments"]["reserved"])
    Original = ReservedPath.read_bytes()
    write(ReservedPath, [*read(ReservedPath), Receipt.stem.removesuffix("-training")])
    ExperimentQueue.ReceiptInputs.cache_clear()
    StartIndex = len(Opened)
    require(ExperimentQueue.signal(Config) != Before, "reservation did not wake the supervisor")
    require(str(Receipt.resolve()).lower() not in Opened[StartIndex:], "a newly reserved receipt was opened")
    ReservedPath.write_bytes(Original)
    require(ExperimentQueue.signal(Config) == Before, "lifting the reservation did not restore the wake signal")


# returned evidence should remain usable only while registry and training inputs agree
def returned(root, args, ok):
    config = fixture(root, args)
    drain(config)
    body = read(requests(root)[0])
    rows = queue(root)
    for gap, words in {'2': 'no parameter domain', '3': 'every control is already retained', '4': 'the reader names no field', '5': 'parabola-focus-7 is reserved'}.items():
        require(rows[gap]['state'] == 'refused' and rows[gap]['request'] is None and words in rows[gap]['reason'], f'gap {gap}: ' + str(rows[gap]))
        print('  refused: ' + rows[gap]['reason'])
    require('moForeign_c' in rows['4']['reason'], 'the foreign record was not named')
    ok('four gaps that no capture can settle were refused with the missing capability')

    for experiment in body['experiments']:
        training, reserved = experiment['training'], experiment['reserved']
        for part in (training, reserved):
            uses = [save['use'] for save in part['saves']]
            require(uses.count('repeat') == 2 and 'driving_edit' in uses and 'negative_control' in uses, 'a control is missing')
            require(all(save['change'] is None or save['change'].get('from') != save['change'].get('to', 0) for save in part['saves']), 'an edit changes nothing')
        used = [{save['change']['to'] for save in part['saves'] if save['use'] == 'driving_edit'} for part in (training, reserved)]
        require(training['case_sha256'] != reserved['case_sha256'] and not used[0] & used[1], 'the reserved case is not independent')
    require(body['capture_authorized'] is False and body['planned_captures'] == 4 and len(body['explanations']) == 2, 'unexpected request')
    ok('the request holds repeats, one-input edits, inch controls and separate reserved cases for both recipes')

    stamp, count = requests(root)[0].stat().st_mtime_ns, len(runs(root))
    for _ in range(2):
        drain(config)
    require(requests(root)[0].stat().st_mtime_ns == stamp and len(runs(root)) == count == 5, 'a repeated wake did work again')
    if sys.platform == 'win32':
        held = [hold(root / 'queue' / name, 1) for name in ('Queue.json',)] + [hold(requests(root)[0], .6)]
        drain(config)
        [thread.join() for thread in held]
        thread = hold(requests(root)[0], 12)
        try:
            command(config, 'wake')
        except ValueError as error:
            require('experiment queue' in str(error), 'the wake failed elsewhere: ' + str(error))
        else:
            raise AssertionError('a file held for a long time was ignored')
        require(read(root / 'store/GapProgress.json')['counts_by_state'] == {'waiting_evidence': 5}, 'a held file damaged the gap report')
        thread.join()
        drain(config)
        ok('repeated wakes changed nothing; files held by another process were waited for, and a long hold only delayed the queue')

    unchanged = requests(root)[0]
    name = unchanged.stem
    status = root / 'registry/Experiments' / (name + '.json')
    before = ExperimentQueue.signal(read(config))
    require(capture(root, args, 3) == {'batches': [], 'charges': 0} and read(status)['state'] == 'pending', 'the registry passed its experiment budget')
    require(ExperimentQueue.signal(read(config)) != before, 'a registry report does not wake the supervisor')
    write(root / 'queue/Requests' / ('e' * 64 + '.json'), dict(body, planned_captures=0))
    wrong = dict({k: v for k, v in body.items() if k != 'id'}, capture_tools='c' * 40)
    write(root / 'queue/Requests' / (digest(wrong) + '.json'), dict(wrong, id=digest(wrong)))
    result = capture(root, args)
    require(result['charges'] == 4 and sorted(sum(result['batches'], [])) == sorted(f'{r}-{p}' for r in ('curve-helix', 'curve-spiral') for p in ('training', 'reserved')),
            'unexpected captures: ' + str(result))
    require(capture(root, args) == {'batches': [], 'charges': 4}, 'a second registry run captured again')
    refusals = {p.stem: read(p) for p in status.parent.glob('*.json') if p != status}
    require(len(refusals) == 2 and all(r['state'] == 'refused' and not r['roles'] for r in refusals.values()), 'a forged or outdated request was captured')
    for path in requests(root):
        if path != unchanged:
            path.unlink()
    ok('the registry kept its own budget, refused an edited request and one for other tools, and captured each case once')

    folder = root / 'registry/Captures' / ('experiment-' + name[:24])
    receipt_path = folder / 'curve-helix-training.json'
    saved = {path: path.read_bytes() for path in (status, receipt_path)}
    archives = {row['file']: Path(row['path']) for row in read(receipt_path)['archives']}
    edited, baseline = next(p for n, p in archives.items() if '-edit-' in n), next(p for n, p in archives.items() if 'baseline-a' in n)
    saved[edited] = edited.read_bytes()

    def forge(change):
        receipt, told = read(receipt_path), read(status)
        change(receipt)
        write(receipt_path, receipt)
        told['roles']['curve-helix-training']['receipt_sha256'] = sha256(receipt_path.read_bytes()).hexdigest()
        write(status, told)

    def outside(receipt):
        receipt['archives'][0]['path'] = str(root / baseline.name)
        shutil.copyfile(baseline, root / baseline.name)
        shutil.copyfile(baseline.with_name('measurements.json'), root / 'measurements.json')

    trials = {'a changed save': lambda: edited.write_bytes(b'other bytes'), 'a lost save': edited.unlink,
              'a changed receipt': lambda: receipt_path.write_bytes(saved[receipt_path] + b' '),
              'a partial receipt': lambda: forge(lambda r: r['archives'].pop()), 'a repeated save': lambda: forge(lambda r: r['archives'][1].update(sha256=r['archives'][0]['sha256'])),
              'another case': lambda: forge(lambda r: r['case']['parameters'].update(height_mm=11.0)), 'other tools': lambda: forge(lambda r: r.update(capture_tools='0' * 40)),
              'two application builds': lambda: forge(lambda r: r['measurements'].update(exact_application_build='other')), 'a save outside the batches': lambda: forge(outside),
              'a malformed report': lambda: status.write_text('[]', encoding='utf-8'), 'capture errors': lambda: forge(lambda r: r['measurements'].update(errors=['synthetic'])),
              'a rejected reserved case': lambda: write(status, dict(read(status), roles={k: dict(v, outcome='rejected' if 'reserved' in k else v['outcome'])
                                                                                       for k, v in read(status)['roles'].items()}))}
    for label, damage in trials.items():
        damage()
        state, reason = ExperimentQueue.collect(read(config))[name]
        require(state == 'result_refused' and not (root / 'queue/Returned').exists(), f'{label} was accepted: {state} {reason}')
        print(f'  {label}: {reason[:170]}')
        for path, raw in saved.items():
            path.write_bytes(raw)
    write(root / 'Reserved.json', ['parabola-focus-7', 'curve-spiral'])
    require(name not in ExperimentQueue.collect(read(config)) and not (root / 'queue/Returned').exists(), 'captures of a newly reserved recipe were returned')
    write(root / 'Reserved.json', ['parabola-focus-7'])
    edited.write_bytes(b'other bytes')
    drain(config)
    require(queue(root)['1']['state'] == 'result_refused' and len(runs(root)) == 5, 'the gap was repeated with refused captures')
    edited.write_bytes(saved[edited])
    ok(f'{len(trials)} bad, partial or mismatched results were refused with a reason, captures of a newly reserved recipe were not returned, and the gap was not retried')

    opened = []
    reserved = {str(path).lower() for path in (root / 'registry/Batches').rglob('*.SLDPRT') if read(path.with_name('measurements.json'))['configured_case']['parameters']
                in [e['reserved']['case']['parameters'] for e in body['experiments']]}
    require(len(reserved) == 8, 'the check did not find the reserved saves')
    sys.addaudithook(lambda event, values: opened.append(str(values[0]).lower()) if event == 'open' else None)
    require(ExperimentQueue.collect(read(config))[name][0] == 'returned', 'good captures were refused')
    require(str(edited).lower() in opened and not reserved & set(opened), 'a reserved save was opened')
    value = drain(config)
    again = runs(root)[5:]
    require(len(again) == 1 and again[0][0] == '1' * 16 and len(again[0][1]) == 8 and all('-training:' in row for row in again[0][1]), 'unexpected retry: ' + str(again))
    require(value['counts_by_state'] == {'completed': 1, 'waiting_evidence': 4} and queue(root)['1']['state'] == 'returned', 'the gap did not take its captures')
    drain(config)
    require(len(runs(root)) == 6 and len(requests(root)) == 1, 'the answered gap was repeated')
    ok('good captures went back to their gap only; it was retried once with the training saves, and no reserved save was opened')

    names = lambda: {item['gap'][0]: item['id'] for item in inputs(config)[2]}
    first = names()
    edited.write_bytes(b'other bytes')
    other = names()
    require([gap for gap in first if other[gap] != first[gap]] == ['1'], 'a changed returned save must rename the job of its own gap only')
    edited.write_bytes(saved[edited])
    require(names() == first, 'a restored returned save kept another name')
    ok('a returned save that changed later renamed the job of its own gap only')

    path = next((root / 'queue/Returned').glob('*.json'))
    raw = path.read_bytes()
    CheckWakeFiles(read(config), edited, receipt_path, opened)
    before = ExperimentQueue.signal(read(config))
    require(ExperimentQueue.signal(read(config)) == before, 'an unchanged training return caused another wake')
    for dependency in (unchanged, receipt_path):
        saved_dependency = dependency.read_bytes()
        dependency.write_bytes(saved_dependency + b' ')
        require(ExperimentQueue.signal(read(config)) != before, f'an edited {dependency.name} did not wake the supervisor')
        dependency.unlink()
        require(ExperimentQueue.signal(read(config)) != before, f'a missing {dependency.name} did not wake the supervisor')
        dependency.write_bytes(saved_dependency)
        require(ExperimentQueue.signal(read(config)) == before, f'a restored {dependency.name} did not restore the signal')
    require(not reserved & set(opened), 'the wake check opened a reserved save')
    ok('changed and missing requests or training receipts wake the supervisor; repeated checks stay stable')
    for change in (dict(qualification=True), dict(training_only=False), dict(gap='0' * 16),
                   dict(request='1' * 64), dict(roster=read(path)['roster'][1:])):
        write(path, dict(json.loads(raw), **change))
        require(not ExperimentQueue.returned(read(config)), 'a substituted training return stayed with the gap')
        require(ExperimentQueue.signal(read(config)) != before, 'a substituted return did not wake the supervisor')
    path.write_bytes(raw)
    write(status, dict(read(status), state='withdrawn'))
    require(not ExperimentQueue.returned(read(config)), 'a withdrawn registry report stayed with the gap')
    status.write_bytes(saved[status])
    require(list(ExperimentQueue.returned(read(config))) == [body['root']], 'the restored report was not read')
    require(not reserved & set(opened), 'a reserved save was opened during recheck')
    ok('substituted rosters and a withdrawn registry report invalidated the return')
    write(path, dict(read(path), capture_tools='f' * 40))
    require(not ExperimentQueue.returned(read(config)), 'saves of other capture tools stayed with the gap')
    path.write_bytes(raw)
    write(root / 'Reserved.json', ['parabola-focus-7', 'curve-spiral'])
    value = drain(config)
    require(value['counts_by_state'] == {'waiting_evidence': 5} and not requests(root) and 'curve-spiral is reserved' in queue(root)['1']['reason'],
            'saves of a recipe reserved after their return stayed with the gap')
    write(root / 'Reserved.json', ['parabola-focus-7'])
    require(list(ExperimentQueue.returned(read(config))) == [body['root']] and len(runs(root)) == 6, 'a withdrawn roster was used or lost')
    ok('returned saves are withdrawn when their recipe is reserved later or the capture tools change, and no worker runs with them')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--outstanding-only', action='store_true', help='exercise the two completed report routes with synthetic captures')
    parser.add_argument('--registry-root', type=Path, required=True, help='clean checkout whose registry reads the queue')
    parser.add_argument('--registry-revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.registry_root = args.registry_root.resolve(strict=True)
    base = args.output.resolve()
    base.mkdir(parents=True, exist_ok=False)
    passed = []

    def ok(message):
        passed.append(message)
        print(message, flush=True)

    if args.outstanding_only:
        ok(exposure_routes(base, args))
        ok(pinned_inserts(base, args))
        ok(outstanding(base, args))
        root = base / 'outstanding'
        print(json.dumps(dict(registry_revision=args.registry_revision, registry=read(root / 'RegistryMode.json')['mode'],
                              requests={row['decision']: row['request'] for row in queue(root).values()},
                              captures='synthetic', native_acceptance='not_established'), sort_keys=True))
        return
    with ThreadPoolExecutor(2) as pool:
        others = [pool.submit(section, base, args) for section in (switched_off, interrupted, outdated, over_budget, withdrawn, outstanding, exposure_routes)]
        returned(base / 'main', args, ok)
        for section in others:
            ok(section.result())
    print(json.dumps({'result': 'PASS', 'passed': len(passed), 'platform': sys.platform, 'registry_revision': args.registry_revision,
                      'captures': 'synthetic; SOLIDWORKS was not started', 'native_acceptance': 'not_established'}, indent=2))


if __name__ == '__main__':
    if sys.argv[1:2] == ['--worker']:
        sys.exit(worker(sys.argv[2]))
    if sys.argv[1:2] == ['--registry']:
        automation = Path(os.environ['CHECK_REGISTRY']) / 're/automation'
        sys.modules.pop('Records')
        sys.path[:0] = [str(p) for p in (automation, automation.parents[1] / 'src', automation / 'InferenceGrid/Authoring', automation / 'InferenceGrid/Authoring/Independent')]
        sys.exit(registry(sys.argv[2], int(sys.argv[3]), sys.argv[4:] == ['--paired']))
    main()
