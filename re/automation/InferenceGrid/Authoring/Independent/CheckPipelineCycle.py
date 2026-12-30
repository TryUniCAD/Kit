# SPDX-License-Identifier: MIT
"""Run intake, ranking, an experiment request, its returned captures, a frozen rule and a repair under one supervisor, and check every progress report."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
from CheckExperimentQueue import BOTH, capture, report as decision_report, requests, runs, worker as decide
from CheckGapModelRepair import RECIPE, git, template
from CheckGapProgress import write
from CheckGapSupervision import AUTHOR, launch, read, require, stop, wait_for
from CheckUnattended import PARTS, ROOT
from GapProgress import atomic, hash_file
from Processes import process_start
from RepairTickets import Publish

SELF = Path(__file__).resolve()
PYTHON = [sys.executable, '-B']


def selected():
    selection = read(Path(os.environ['GAP_SELECTION']))
    return selection['decisions'][int(os.environ['GAP_INDEX'])]


def design(folder):
    """Stand in for the decision worker: name two recipes whose controls are missing, then accept the returned saves."""
    gap = selected()['gap']
    write(Path(folder) / 'Reports.json', {gap: decision_report(gap, ['curve-helix', 'curve-spiral'], [BOTH, BOTH])})
    return decide(folder)


def investigate(pin):
    """Stand in for the reader stop worker: name one reader cause on the part that the repair registry holds."""
    job, decision, result = os.environ['GAP_JOB'], selected(), Path(os.environ['GAP_RESULT'])
    if decision['stage'] != 'undecoded_feature' or 'entity and constraint' not in decision['reason']:
        atomic(result, dict(job=job, outcome='waiting_evidence', reason='stand-in: no reader cause for this gap', evidence=[]))
        return 0
    path = result.with_name('ReaderStops.json')
    gap = {k: decision.get(k) for k in ('gap', 'stage', 'reason', 'owner', 'field')}
    stopped = dict(reader_frame=dict(origin='reader', module='src/convert/Reader.py', line=25),
                   position=dict(stream='Contents/CMgr', record_start=100, stream_offset=120))
    gap.update(gap_status='open', reproduced_on=[pin], likely_cause=dict(status='hypothesis', statement='Synthetic reader cause', evidence=['recorded stop']),
               groups=[dict(source_sha256=[pin], example=dict(sha256=pin, stop=stopped))])
    atomic(path, dict(schema_version=1, capture_authorized=False, reader_edited=False,
                      reader_revision=read(Path(os.environ['GAP_RANKING']))['reader_revision'], gaps=[gap]))
    atomic(result, dict(job=job, outcome='completed', reason='stand-in reader report', evidence=[dict(path=str(path), sha256=hash_file(path))]))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--reader-root', type=Path, required=True)
    parser.add_argument('--reader-revision', required=True)
    parser.add_argument('--registry-root', type=Path, required=True, help='clean checkout whose registry reads the experiment queue')
    parser.add_argument('--registry-revision', required=True)
    parser.add_argument('--dispatcher', type=Path, required=True, help='RepairDispatch.py of a checkout that records usage')
    parser.add_argument('--replay-argv', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.registry_root = args.registry_root.resolve(strict=True)
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    revision = git(ROOT, 'rev-parse', 'HEAD')
    guard, output, folder, store, cycle = (root / n for n in ('guard', 'output', 'parts', 'store', 'experiments'))
    for path in (guard, output, folder, cycle):
        path.mkdir()
    for name, source in PARTS.items():
        shutil.copyfile(source, folder / name)
    pin = hash_file(folder / 'plain.SLDPRT')

    reader, owner, repairs, _, _ = template(root / 'repair', args.reader_root.resolve(strict=True))
    git(reader, 'checkout', '--quiet', '--detach', args.reader_revision)
    Publish(repairs / 'Summary.json', dict(revision=git(owner, 'rev-parse', 'HEAD'), state='drained'))
    registry_config, prices, names, starts = (root / n for n in ('Registry.json', 'Prices.json', 'Names.json', 'starts.txt'))
    Publish(registry_config, dict(output=str(repairs), reader=str(reader), reader_revision=args.reader_revision))
    rate = dict(input=1, cached=0.5, output=10)
    Publish(prices, dict(currency='TEST', models={'gpt-6.1-terra': rate, 'gpt-6.1-sol': rate}))
    Publish(names, ['parabola-focus-7'])

    pinned = ['--reader-root', str(args.reader_root), '--reader-revision', args.reader_revision]
    gap, repair, config = root / 'Gap.json', root / 'Repairs.json', guard / 'SupervisorConfig.json'
    write(gap, {'intake': {'folder': str(folder), 'state': str(root / 'intake'), 'revision': revision,
                           'reader': {'root': str(args.reader_root), 'revision': args.reader_revision}},
                'store': str(store), 'stop_marker': str(guard / 'Stop.json'), 'timeout_seconds': 1800,
                'workers': {'retained_controls': [*PYTHON, str(HERE / 'RetainedWorker.py'), *pinned, '--output', str(root / 'retained')],
                            'design_decision': [*PYTHON, str(SELF), '--design', str(cycle)],
                            'investigate_reader': [*PYTHON, str(SELF), '--investigate', pin]},
                'rule_workers': {'extrude-midplane': [*PYTHON, str(HERE / 'RuleWorker.py'), *pinned, '--output', str(root / 'rule'),
                                                      '--rule-store', str(root / 'rules'), '--replay-argv', str(args.replay_argv.resolve())]},
                'experiments': {'enabled': True, 'queue': str(cycle / 'queue'), 'capture_budget': 8, 'reserved': str(names),
                                'registry': {'root': str(args.registry_root), 'revision': args.registry_revision, 'output': str(cycle / 'registry')}}})
    write(repair, dict(gap_config=str(gap), registry_config=str(registry_config), repo=str(owner), worktrees=str(root / 'trees'),
                       dispatcher=[*PYTHON, str(args.dispatcher.resolve(strict=True)), '--prices', str(prices)],
                       agent_command=[*PYTHON, str(HERE / 'CheckGapModelRepair.py'), '--provider', 'reject', str(starts)],
                       reserved=str(names), max_calls=4, timeout_seconds=600))
    write(guard / 'Status.json', {'status': 'settled', 'pending_capture_batches': 0, 'reason': 'no eligible progress-qualified successor cohort'})
    bound = lambda path: dict(config=str(path), sha256=hash_file(path))
    write(config, dict(revision=revision, output=str(output), workers={}, snapshot=hash_file(guard / 'Status.json'),
                       gap_progress=bound(gap), gap_repairs=bound(repair)))

    timeline, passed = [], []

    def jobs():
        with sqlite3.connect((store / 'ledger.sqlite3').as_uri() + '?mode=ro', uri=True, timeout=10) as db:
            return {row[0]: row[1:] for row in db.execute("SELECT id,kind,state,attempts FROM jobs WHERE kind LIKE 'gap.%'")}

    def observe(stage):
        """Ask the public status command, then compare its answer with the ledger itself."""
        result = subprocess.run([*PYTHON, str(HERE / 'PipelineStatus.py'), '--config', str(gap), '--supervisor', str(output / 'Supervisor.json'),
                                 '--model-calls', '--json'], capture_output=True, text=True, encoding='utf-8', timeout=300, env=dict(os.environ, PYTHONUTF8='1'))
        require(result.returncode == 0, f'{stage}: no current report: ' + (result.stderr or result.stdout)[-1500:])
        value = json.loads(result.stdout)['pipeline']
        write(root / f'Report-{len(timeline)}.json', value)
        known = jobs()
        named = [row['id'] for row in value['blocked']]
        require(value['complete'] is False and value['accepted_capabilities'] == 0 and value['native_acceptance'] == 'not_established', stage + ': claimed acceptance')
        require(value['discovery']['verified_results'] == sum(row[1] == 'completed' for row in known.values()), stage + ': verified results differ from the ledger')
        require(len(set(named)) == len(named) == sum(group['count'] for group in value['hold_groups']), stage + ': holds are lost or repeated')
        require(sum(value['counts_by_state'].values()) == sum(value['counts_by_decision'].values()), stage + ': counts disagree')
        timeline.append(dict(stage=stage, at=time.time(), supervisor=value['supervisor']['state'], work_state=value['work_state'], counts=value['counts_by_state'],
                             verified=value['discovery']['verified_results'], blocked=len(named), model_calls=value['model_calls'],
                             sha256=sha256((root / f'Report-{len(timeline)}.json').read_bytes()).hexdigest()))
        write(root / 'Timeline.json', timeline)
        return value

    def ok(message):
        passed.append(message)
        print(message, flush=True)

    def settled():
        workers = read(output / 'Supervisor.json').get('workers', {})
        gaps, sent = workers.get('gap_progress', {}), workers.get('gap_repairs', {})
        current = read(store / 'GapProgress.json')
        return (current and gaps.get('state') == 'waiting' and sent.get('state') == 'waiting' and not current.get('running') and not current.get('next_action')
                and Counter(row['state'] for row in current['blocked'])['evidence_changed'] == 0 and current)

    def supervisor():
        return read(output / 'Supervisor.json')

    process = launch(AUTHOR / 'SuperviseResearch.py', config)
    try:
        wait_for(lambda: requests(cycle), 'no experiment was requested without help', 600)
        wait_for(lambda: starts.is_file() and settled(), 'the repair did not run and settle without help', 900)
        first = observe('experiment requested and repair finished')
        require(first['supervisor']['state'] == 'running', 'a running supervisor was reported as ' + first['supervisor']['state'])
        require(first['work_state'] == 'no_eligible_work', 'waiting for captures was reported as ' + first['work_state'])
        before, asked = jobs(), requests(cycle)
        chosen, = [row for row in first['blocked'] if row['decision'] == 'design_decision']
        require(chosen['state'] == 'waiting_evidence' and before[chosen['id']][2] == 1, 'the gap that asks for captures is not reported as waiting')
        rules = [key for key, row in before.items() if row[0].endswith('.offline_rule')]
        require(len(rules) == 1 and before[rules[0]][2] == 1, 'the frozen rule was not evaluated once')
        require(any(row['decision'] == 'exposure_held' and row['state'] == 'waiting_owner' for row in first['blocked']), 'a capture left its owner')
        ok('real parts were read and ranked; the retained controls, the frozen rule and a capture request followed without help')

        sent = [row for row in read(store / 'GapRepairs.json')['gaps'] if row['status'] == 'repair_exhausted']
        calls = first['model_calls']
        require(len(sent) == 1 and len(starts.read_text().splitlines()) == 2, 'the repair did not use exactly its two attempts')
        require(calls['ledger_settled_calls'] == 2 and calls['ledger_reserved_calls'] == 0 and calls['actual_usd'] is None, 'model calls are misreported: ' + json.dumps(calls))
        ok('one reader gap went to the repair dispatcher; both rejected attempts are reported and nothing was accepted')

        identity = supervisor()
        os.kill(identity['pid'], 9 if sys.platform != 'win32' else 15)
        process.kill()
        process.communicate(timeout=20)
        wait_for(lambda: process_start(identity['pid'], live=True) != identity['start'], 'the supervisor survived', 20)
        value = observe('supervisor killed')
        require(value['supervisor']['state'] == 'not running', 'a killed supervisor was reported as ' + value['supervisor']['state'])
        ok('a killed supervisor is reported as not running, and its verified results stay')

        captured = capture(cycle, args)
        require(captured['charges'] == 4 and capture(cycle, args) == {'batches': [], 'charges': 4}, 'unexpected registry captures: ' + json.dumps(captured))
        process = launch(AUTHOR / 'SuperviseResearch.py', config)
        wait_for(lambda: supervisor().get('pid') != identity['pid'], 'no replacement supervisor', 60)
        wait_for(lambda: any(row[1] == 'completed' and row[0].endswith('.design_decision') for row in jobs().values()) and settled(),
                 'the returned captures did not settle their gap', 600)
        value = observe('captures returned')
        after = jobs()
        require(value['supervisor']['state'] == 'running' and value['discovery']['verified_results'] == first['discovery']['verified_results'] + 1, 'the retry was not reported')
        require({k: v for k, v in after.items() if k in before} == {k: before[k] for k in before if k in after}, 'the restart repeated finished work')
        tried = runs(cycle)
        require(len(tried) == 2 and tried[0][1] is None and len(tried[1][1]) == 8 and all('-training:' in row for row in tried[1][1]), 'unexpected retry: ' + json.dumps(tried))
        require([p.name for p in requests(cycle)] == [p.name for p in asked] and len(starts.read_text().splitlines()) == 2, 'the restart asked or paid again')
        ok('after a restart, the captures of the same request reached their gap; it was retried once and nothing else ran again')

        stop(process, guard)
        value = observe('stopped')
        require(value['supervisor']['state'] == 'stopped' and value['work_state'] == 'stopped', 'a stopped run was reported as ' + value['supervisor']['state'])
        require({k: v[2] for k, v in jobs().items()} == {k: v[2] for k, v in after.items()}, 'work ran after the stop')
        ok('the stop marker ended the run, and the report says so')
    finally:
        if process.poll() is None:
            stop(process, guard)
    print(json.dumps({'result': 'PASS', 'passed': len(passed), 'revision': revision, 'platform': sys.platform, 'reports': len(timeline),
                      'real': 'supervisor, intake, reader, ranking, retained controls, frozen rule, experiment queue, registry intake and charges, repair dispatcher, status command',
                      'stand_ins': 'design decision, reader cause, native SOLIDWORKS batch, model provider, supervisor polling interval',
                      'native_acceptance': 'not_established'}, indent=2))


if __name__ == '__main__':
    if sys.argv[1:2] == ['--design']:
        sys.exit(design(sys.argv[2]))
    if sys.argv[1:2] == ['--investigate']:
        sys.exit(investigate(sys.argv[2]))
    main()
