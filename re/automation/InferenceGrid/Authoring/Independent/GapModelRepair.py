# SPDX-License-Identifier: MIT
"""One pass that sends the next eligible gap through the existing repair dispatcher, within a call budget."""
import argparse
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time

from GapProgress import atomic, hash_file, job_directory, read, reported
from Records import digest
from RepairTickets import Read
from Supervisor import Busy, lock

LINK = Path(__file__).resolve().with_name('GapRepairLink.py')
FIELDS = {'gap_config', 'registry_config', 'repo', 'worktrees', 'dispatcher', 'agent_command', 'reserved', 'max_calls'}
ATTEMPTS = 2
RECIPE_RUNS = 16
# The provider script tries a second model when the first one is refused.
CALLS_PER_ATTEMPT = 2
FINAL = ('repair_exhausted', 'repair_proposed_replay_needed')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def settings(path):
    cfg = read(path)
    require(isinstance(cfg, dict) and FIELDS <= cfg.keys() <= FIELDS | {'timeout_seconds'}, 'invalid gap repair configuration')
    require(all(isinstance(cfg[k], str) and Path(cfg[k]).is_absolute() for k in ('gap_config', 'registry_config', 'repo', 'worktrees', 'reserved')),
            'all configured paths must be absolute')
    require(all(isinstance(cfg[k], list) and cfg[k] and all(isinstance(v, str) and v for v in cfg[k])
                and Path(cfg[k][0]).is_absolute() for k in ('dispatcher', 'agent_command')), 'each command must be a nonempty argv')
    require(type(cfg['max_calls']) is int and cfg['max_calls'] > 0, 'an explicit model call budget is required')
    cfg.setdefault('timeout_seconds', 1800)
    require(type(cfg['timeout_seconds']) is int and cfg['timeout_seconds'] > 0, 'invalid timeout')
    return cfg


def link(cfg, command, job):
    result = subprocess.run([sys.executable, '-B', str(LINK), '--config', cfg['gap_config'], '--registry-config', cfg['registry_config'],
                             '--repo', cfg['repo'], '--attempts', str(ATTEMPTS), '--reserved', cfg['reserved'], command, job],
                            capture_output=True, text=True, encoding='utf-8', timeout=900)
    if result.returncode:
        raise ValueError(result.stderr.strip()[-600:] or 'gap repair link failed')
    return json.loads(result.stdout)


def evidence_state(item):
    """A replaced worker or a repeated attempt gives a gap a new job, but not new evidence."""
    return digest({k: item['identity'].get(k) for k in ('gap', 'reader_revision', 'sources', 'evidence')})


def bound(attempts, job):
    folder = job_directory(attempts, job)
    return folder / 'repair-ticket.json' if (folder / 'repair-ticket.json').is_file() else None


def hold(registry, targets, stop_marker):
    if stop_marker.exists():
        return 'the gap stop marker exists'
    if (registry / 'PauseRepairs.json').exists():
        return 'the operator paused repairs'
    after = max(Read(root / 'Repairs' / 'ProviderRetry.json', {}).get('after', 0) for root in (registry, *targets))
    if after > time.time():
        return 'the model provider is unavailable until ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(after))
    return None


def recipe_runs(registry, targets, own, recipe):
    counts = registry / 'Repairs' / 'RecipeRuns.json'
    require(counts.is_file() or not (registry / 'Repairs' / 'Dispatch.log').exists(), 'registry repair run counts are missing')
    return sum(Read(root / 'Repairs' / 'RecipeRuns.json', {}).get(recipe, {}).get('runs', 0)
               for root in (registry, *targets) if root != own)


def spent(budget):
    return sum(row['reserved'] if row['calls'] is None else row['calls'] for row in budget)


def calls(repairs, before, started):
    records = [read(p) for p in (repairs / 'Usage').glob('*.json') if p.name not in before]
    if not records:
        # Without a record, an attempt log written since the start still shows that a model may have run.
        ran = any(p.stat().st_mtime >= started - 1 for p in (repairs / 'Attempts').glob('*/*.log'))
        return None if ran else 0
    if any(r['outcome'] == 'unfinished' or r['calls'] == 'unknown' for r in records):
        return None
    return sum(len(r['calls']) for r in records)


def dispatch(cfg, binding, runs, stop_marker, log):
    state = Read(Path(binding['output']) / 'Repairs' / 'DispatchState.json', {}).get(binding['id'], 0)
    argv = [*cfg['dispatcher'], '--output', binding['output'], '--registry-config', binding['registry_config'], '--repo', cfg['repo'],
            '--worktrees', cfg['worktrees'], '--agents', '1', '--attempts', str(min(state + 1, ATTEMPTS)),
            '--recipe-runs', str(runs), '--timeout', str(cfg['timeout_seconds']), '--poll-seconds', '1', '--once',
            '--agent-command', *cfg['agent_command']]
    with log.open('ab') as stream, subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=stream, stderr=stream) as process:
        try:
            while process.poll() is None:
                if stop_marker.exists():
                    raise ValueError('the gap stop marker appeared during a repair')
                time.sleep(.2)
        finally:
            if process.poll() is None:
                process.kill()
    require(process.returncode == 0, f'the repair dispatcher exited with {process.returncode}; inspect {log.name}')


def step(cfg):
    _, paths, items, _, _ = reported(cfg['gap_config'])
    store = paths['store'].resolve(strict=True)
    registry = Path(read(cfg['registry_config'])['output']).resolve(strict=True)
    attempts, home = store / 'gap-attempts', store / 'gap-repairs'
    home.mkdir(exist_ok=True)
    owner = lock(store / 'GapRepairs.lock')
    try:
        report_path, claims_path, budget_path = store / 'GapRepairs.json', store / 'GapRepairClaims.json', store / 'GapRepairBudget.json'
        claims, budget = Read(claims_path, {}), Read(budget_path, [])
        refusals = Read(report_path, {}).get('refusals', {})
        summary = hash_file(registry / 'Summary.json')
        marker = paths['stop_marker']
        targets = [p for p in home.iterdir() if p.is_dir() and not p.name.startswith('.')]
        rows, kept, sent = [], {}, False
        wait = hold(registry, targets, marker)
        for item in items:
            if item['decision'] not in ('repair_tool', 'investigate_reader'):
                continue
            job, state = item['id'], evidence_state(item)
            row = dict(job=job, gap=item['gap'])
            rows.append(row)
            earlier = claims.get(state)
            if earlier and earlier != job and bound(attempts, earlier):
                row.update(status='held', reason='this evidence already has a ticket under ' + earlier)
                continue
            try:
                binding_path = bound(attempts, job)
                result = None
                if binding_path:
                    result = Read(binding_path.with_name('repair-result.json'), {})
                    if result.get('status') not in FINAL and not marker.exists():
                        result = link(cfg, 'collect', job)
                    row.update(status=result.get('status', 'repair_pending'), ticket=read(binding_path)['id'], reason=result.get('reason', 'waiting'))
                    if result.get('status') in FINAL:
                        continue
                room = (cfg['max_calls'] - spent(budget)) >= CALLS_PER_ATTEMPT
                if sent or wait or not room:
                    row.setdefault('status', 'waiting')
                    if not sent and not wait:
                        wait = f"the budget of {cfg['max_calls']} model calls is used up"
                    continue
                key = digest([job, summary, hash_file(cfg['reserved'])])
                if not binding_path and key in refusals:
                    kept[key] = refusals[key]
                    row.update(status='not_eligible', reason=refusals[key])
                    continue
                if earlier != job:
                    claims[state] = job
                    atomic(claims_path, claims)
                try:
                    binding = link(cfg, 'export', job)
                except ValueError as error:
                    # A gap that is running or changing is only busy, and a published ticket is never forgotten.
                    if not binding_path and not re.search('running|changed|stale|stop marker|requires a finished report|another supervisor holds', str(error)):
                        kept[key] = str(error)
                    row.update(status='not_eligible', reason=str(error))
                    continue
                target = Path(binding['output'])
                row['ticket'] = binding['id']
                left = RECIPE_RUNS - recipe_runs(registry, targets, target, binding['recipe'])
                own = Read(target / 'Repairs' / 'RecipeRuns.json', {}).get(binding['recipe'], {}).get('runs', 0)
                if own >= left:
                    row.update(status='held', reason=f"recipe {binding['recipe']} reached its limit of {RECIPE_RUNS} repair runs")
                    continue
                wait = hold(registry, targets, marker)
                if wait:
                    row.update(status='repair_pending', reason=wait)
                    continue
                usage = {p.name for p in (target / 'Repairs' / 'Usage').glob('*.json')}
                charge = dict(job=job, started=time.time(), reserved=CALLS_PER_ATTEMPT, calls=None)
                budget.append(charge)
                atomic(budget_path, budget)
                sent = True
                try:
                    dispatch(cfg, binding, left, marker, store / 'GapRepairDispatch.log')
                except (OSError, ValueError, subprocess.SubprocessError) as error:
                    wait = str(error)
                    raise
                finally:
                    charge['calls'] = calls(target / 'Repairs', usage, charge['started'])
                    atomic(budget_path, budget)
                result = link(cfg, 'collect', job)
                row.update(status=result['status'], reason=result['reason'])
                if charge['calls'] == 0:
                    wait = 'the dispatcher started no model; it needs 6 GiB of free memory'
                wait = hold(registry, [*targets, target], marker) or wait
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
                row.update(status='held', reason=str(error)[-600:])
        report = dict(status='waiting' if wait or not sent else 'ready', wait=wait or (None if sent else 'no gap can be sent to repair now'),
                      budget=dict(max_calls=cfg['max_calls'], charged=spent(budget)), gaps=rows, refusals=kept,
                      native_acceptance='not_established')
        atomic(report_path, report)
        return report
    finally:
        os.close(owner)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--config', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(step(settings(args.config))))
        return 0
    except (Busy, OSError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.SubprocessError) as error:
        print('gap model repair refused: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
