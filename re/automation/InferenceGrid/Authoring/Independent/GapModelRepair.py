# SPDX-License-Identifier: MIT
"""One pass that sends the next eligible gap through the existing repair dispatcher, within a call budget."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

import GapIntake
from GapProgress import atomic, hash_file, job_directory, read, reported
from GapRepairLink import SETTLED, Settled
from Records import digest
from Processes import process_start, start_process, stop_orphan
from RepairTickets import Publish, Read
from RepairVerification import Git
from Supervisor import Busy, lock
from TypedStops import MANIFEST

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


LEVELS = ('low', 'medium', 'high')


def effort_policy(cfg):
    template = cfg['agent_command']
    if 'effort_policy' not in cfg:
        require(not any('{effort}' in arg for arg in template), 'effort placeholder requires authorization')
        return
    policy = cfg['effort_policy']
    require(isinstance(policy, dict) and set(policy) == {'authorized', 'max_units', 'units'}
            and policy['authorized'] is True, 'automatic effort requires explicit authorization')
    units = policy['units']
    require(type(policy['max_units']) is int and policy['max_units'] > 0
            and isinstance(units, dict) and units and units.keys() <= set(LEVELS)
            and all(type(cost) is int and cost > 0 for cost in units.values()), 'invalid effort budget')
    require(template[1:].count('{effort}') == 1 and sum(arg.count('{effort}') for arg in template) == 1,
            'provider must accept one standalone effort argument')


def choose_effort(policy, item, failures, budget):
    units = policy['units']
    used = sum(spent([charge]) * charge.get('effort_units', max(units.values())) for charge in budget)
    remaining = policy['max_units'] - used
    sources = len(set(item['identity']['sources']))
    complexity = int(item['decision'] == 'investigate_reader') + int(sources > 1)
    minimum = min(2, complexity + failures)
    eligible = [level for level in LEVELS[minimum:] if level in units
                and units[level] * CALLS_PER_ATTEMPT <= remaining]
    require(eligible, 'no authorized suitable effort fits the remaining unit budget')
    chosen = min(eligible, key=units.get)
    return dict(effort=chosen, effort_units=units[chosen], units_before=remaining,
                minimum=LEVELS[minimum], prior_failures=failures, sources=sources)


def settings(path, expected=None):
    raw = path.read_bytes()
    cfg = json.loads(raw)
    if expected is not None or isinstance(cfg, dict) and 'effort_policy' in cfg:
        require(hashlib.sha256(raw).hexdigest() == expected, 'missing or stale owner settings pin')
    require(isinstance(cfg, dict) and FIELDS <= cfg.keys() <= FIELDS | {'timeout_seconds', 'registry_sha256', 'effort_policy'}, 'invalid gap repair configuration')
    require(all(isinstance(cfg[k], str) and Path(cfg[k]).is_absolute() for k in ('gap_config', 'registry_config', 'repo', 'worktrees', 'reserved')),
            'all configured paths must be absolute')
    require(all(isinstance(cfg[k], list) and cfg[k] and all(isinstance(v, str) and v for v in cfg[k])
                and Path(cfg[k][0]).is_absolute() for k in ('dispatcher', 'agent_command')), 'each command must be a nonempty argv')
    require(type(cfg['max_calls']) is int and cfg['max_calls'] > 0, 'an explicit model call budget is required')
    effort_policy(cfg)
    cfg.setdefault('timeout_seconds', 1800)
    require(type(cfg['timeout_seconds']) is int and cfg['timeout_seconds'] > 0, 'invalid timeout')
    if 'registry_sha256' in cfg:
        require(isinstance(cfg['registry_sha256'], str) and len(cfg['registry_sha256']) == 64
                and all(c in '0123456789abcdef' for c in cfg['registry_sha256']), 'invalid registry pin')
    return cfg


def registry_record(cfg):
    path = Path(cfg['registry_config'])
    if 'registry_sha256' not in cfg:
        return read(path)
    from hashlib import sha256
    require(path.resolve(strict=True) == path and path.is_file(), 'redirected registry configuration')
    data = path.read_bytes()
    require(sha256(data).hexdigest() == cfg['registry_sha256'], 'registry configuration pin differs')
    return json.loads(data)


def watched_registry(cfg):
    path = Path(cfg['registry_config'])
    registry = registry_record(cfg)
    paths = [path, Path(registry['output']) / 'Repairs' / 'Classes.json', Path(registry['output']) / 'Summary.json']
    if 'registry_sha256' in cfg and 'owner_repo' in registry:
        guard = Path(registry['guard'])
        require(guard.is_absolute() and guard.resolve(strict=True) == guard and guard.is_file()
                and hash_file(guard) == registry['guard_sha256'], 'registry guard changed')
        paths.append(guard)
    return paths


def link(cfg, command, job):
    pin = ['--registry-sha256', cfg['registry_sha256']] if 'registry_sha256' in cfg else []
    result = subprocess.run([sys.executable, '-B', str(LINK), '--config', cfg['gap_config'], '--registry-config', cfg['registry_config'],
                             *pin, '--repo', cfg['repo'], '--attempts', str(ATTEMPTS), '--reserved', cfg['reserved'], command, job],
                            capture_output=True, text=True, encoding='utf-8', timeout=900)
    if result.returncode:
        raise (Settled if result.returncode == SETTLED else ValueError)(result.stderr.strip()[-600:] or 'gap repair link failed')
    return json.loads(result.stdout)


def evidence_state(item):
    """A replaced worker or a repeated attempt gives a gap a new job, but not new evidence."""
    state = {k: item['identity'].get(k) for k in ('gap', 'reader_revision', 'sources', 'evidence')}
    if 'reviewed_roster_sha256' in item['identity']:
        state['reviewed_roster_sha256'] = item['identity']['reviewed_roster_sha256']
    return digest(state)


def basis(cfg, gap, ranking, registry):
    """Pin every input a settled refusal can rest on: the link's checkout, the ranking, the intake listing and the registry records."""
    records = [registry / 'Summary.json', registry / 'Repairs' / 'Classes.json', *sorted((registry / 'Plans').glob('*.json')),
               *sorted((registry / 'Captures').glob('*/*.json'))]
    named = [ranking, MANIFEST, Path(cfg['reserved']), *watched_registry(cfg), *records]
    if 'intake' in gap:
        named.append(GapIntake.settings(gap['intake'])[1] / 'Current.json')
    return digest([cfg.get('registry_sha256'), Git(LINK.parent, 'rev-parse', 'HEAD').stdout.strip(), GapIntake.dependencies([str(LINK)]),
                   [[str(p), hash_file(p) if p.is_file() else None] for p in named]])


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


def own_runs(target, recipe):
    return Read(target / 'Repairs' / 'RecipeRuns.json', {}).get(recipe, {}).get('runs', 0)


def charge_recipe(registry, recipe, amount):
    """Count a gap repair in the registry, under the lock its dispatcher holds while it checks and charges the same limit."""
    repairs = registry / 'Repairs'
    require((repairs / 'RecipeRuns.json').is_file() or not (repairs / 'Dispatch.log').exists(), 'registry repair run counts are missing')
    repairs.mkdir(exist_ok=True)
    until = time.monotonic() + 30
    while True:
        try:
            held = lock(repairs / 'RecipeRuns.lock')
            break
        except Busy:
            if time.monotonic() >= until:
                raise
            time.sleep(.05)
    try:
        runs, gaps = Read(repairs / 'RecipeRuns.json', {}), Read(repairs / 'GapRuns.json', {})
        used = gaps.get(recipe, 0)
        if recipe not in runs:
            # An operator releases a recipe by removing its row, so a missing row starts from the runs counted now.
            runs[recipe] = {'stage': None, 'runs': 0, 'gap_runs': used}
            Publish(repairs / 'RecipeRuns.json', runs)
        if amount > 0 and runs[recipe]['runs'] + used - runs[recipe].get('gap_runs', 0) >= RECIPE_RUNS:
            return False
        Publish(repairs / 'GapRuns.json', dict(gaps, **{recipe: max(0, used + amount)}))
        return True
    finally:
        os.close(held)


def spent(budget):
    return sum(row['reserved'] if row['calls'] is None else row['calls'] for row in budget)


def calls(repairs, before, started, charge):
    data = [p.read_bytes() for p in sorted((repairs / 'Usage').glob('*.json')) if p.name not in before]
    charge['usage_sha256'] = [hashlib.sha256(raw).hexdigest() for raw in data]
    records = [json.loads(raw) for raw in data]
    if not records:
        # Without a record, an attempt log written since the start still shows that a model may have run.
        ran = any(p.stat().st_mtime >= started - 1 for p in (repairs / 'Attempts').glob('*/*.log'))
        return None if ran else 0
    if any(r['outcome'] == 'unfinished' or r['calls'] == 'unknown' for r in records):
        return None
    return sum(len(r['calls']) for r in records)


def custody(cfg, gap, ranking, job):
    """Return a check that proves the ticket again whenever a list of reserved parts has changed since this call."""
    named = [Path(cfg['reserved']), MANIFEST, ranking]
    if 'intake' in gap:
        named.append(GapIntake.settings(gap['intake'])[1] / 'Current.json')

    def stamps():
        return [(p.stat().st_size, p.stat().st_mtime_ns) if p.is_file() else None for p in named]
    def evidence():
        return [(str(path), hash_file(path) if path.is_file() else None) for path in watched_registry(cfg)]
    seen = stamps(), evidence()
    reader = gap.get('intake', {}).get('reader', {})
    reviewed = read(ranking).get('reviewed_roster_sha256') if 'reviewed_rules' in reader else None

    def check():
        nonlocal seen
        if 'reviewed_rules' in reader:
            from ReviewedRead import roster
            try:
                if roster(reader)['sha256'] != reviewed:
                    raise ValueError('reviewed rules changed during dispatch')
            except (OSError, sqlite3.Error, TypeError, KeyError) as error:
                raise ValueError('reviewed rules unavailable during dispatch') from error
        found = stamps(), evidence()
        if found != seen:
            # A failed proof must unwind dispatch and stop its process tree before any retry.
            link(cfg, 'export', job)
            seen = found
    return check


def dispatch(cfg, binding, runs, stop_marker, log, permitted):
    permitted()
    state = Read(Path(binding['output']) / 'Repairs' / 'DispatchState.json', {}).get(binding['id'], 0)
    if 'effort_policy' in cfg:
        require(state == cfg['selected_attempt'], 'attempt changed after effort selection')
    argv = [*cfg['dispatcher'], '--output', binding['output'], '--registry-config', binding['registry_config'], '--repo', cfg['repo'],
            '--worktrees', cfg['worktrees'], '--agents', '1', '--attempts', str(min(state + 1, ATTEMPTS)),
            '--recipe-runs', str(runs), '--timeout', str(cfg['timeout_seconds']), '--poll-seconds', '1', '--once',
            '--agent-command', *cfg['agent_command']]
    with log.open('ab') as stream:
        process, gate = start_process(argv, os.getcwd(), dict(os.environ), stream, stream)
    started = process_start(process.pid, live=True)
    try:
        if sys.platform == 'win32':
            process.resume()
        else:
            os.write(gate, b'x')
            os.close(gate)
        while process.poll() is None:
            if stop_marker.exists():
                raise ValueError('the gap stop marker appeared during a repair')
            permitted()
            time.sleep(.2)
    finally:
        # the model runs below the dispatcher, so the whole tree has to end before the charge is settled
        stopped = process.poll() is not None or stop_orphan(process.pid, started, 2, getattr(process, 'job_name', None))
        if stopped:
            process.wait(timeout=10)
        if sys.platform == 'win32':
            process.close()
        require(stopped, 'the repair process tree could not be stopped')
    require(process.returncode == 0, f'the repair dispatcher exited with {process.returncode}; inspect {log.name}')


def reader_state(store, job):
    """Only skip work on a positive observation. The exporter still owns admission."""
    try:
        db = sqlite3.connect((store / 'ledger.sqlite3').as_uri() + '?mode=ro', uri=True, timeout=0)
        try:
            return db.execute('SELECT state, result FROM jobs WHERE id=?', (job,)).fetchone()
        finally:
            db.close()
    except sqlite3.Error:
        return None


def step(cfg):
    gap, paths, items, _, _ = reported(cfg['gap_config'])
    store = paths['store'].resolve(strict=True)
    registry = Path(registry_record(cfg)['output']).resolve(strict=True)
    attempts, home = store / 'gap-attempts', store / 'gap-repairs'
    home.mkdir(exist_ok=True)
    owner = lock(store / 'GapRepairs.lock')
    try:
        report_path, claims_path, budget_path = store / 'GapRepairs.json', store / 'GapRepairClaims.json', store / 'GapRepairBudget.json'
        claims, budget = Read(claims_path, {}), Read(budget_path, [])
        refusals = Read(report_path, {}).get('refusals', {})
        given = basis(cfg, gap, paths['ranking'], registry)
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
                key = digest([job, given])
                if not binding_path and item['decision'] == 'investigate_reader':
                    observed = reader_state(store, job)
                    if observed and observed[0] != 'completed':
                        row.update(status='waiting', reason='reader investigation has not finished')
                        continue
                    key = digest([job, given, observed[1]]) if observed and observed[1] else None
                if not binding_path and key is not None and key in refusals:
                    kept[key] = refusals[key]
                    row.update(status='not_eligible', reason=refusals[key])
                    continue
                if earlier != job:
                    claims[state] = job
                    atomic(claims_path, claims)
                permitted = custody(cfg, gap, paths['ranking'], job)
                try:
                    binding = link(cfg, 'export', job)
                except ValueError as error:
                    # Any other refusal can end without a new input, and a published ticket is never forgotten.
                    if not binding_path and key is not None and isinstance(error, Settled):
                        kept[key] = str(error)
                    row.update(status='not_eligible', reason=str(error))
                    continue
                target = Path(binding['output'])
                row['ticket'] = binding['id']
                own = own_runs(target, binding['recipe'])
                choice, dispatch_cfg = {}, cfg
                if 'effort_policy' in cfg:
                    failures = Read(target / 'Repairs' / 'DispatchState.json', {}).get(binding['id'], 0)
                    require(type(failures) is int and 0 <= failures < ATTEMPTS, 'invalid or exhausted attempt state')
                    choice = choose_effort(cfg['effort_policy'], item, failures, budget)
                    row.update(choice)
                    dispatch_cfg = dict(cfg, selected_attempt=failures, agent_command=[choice['effort'] if arg == '{effort}' else arg
                                                            for arg in cfg['agent_command']])
                if not charge_recipe(registry, binding['recipe'], 1):
                    row.update(status='held', reason=f"recipe {binding['recipe']} reached its limit of {RECIPE_RUNS} repair runs")
                    continue
                # The charge can wait for a lock, so the holds are read after it.
                wait = hold(registry, [*targets, target], marker)
                if wait:
                    charge_recipe(registry, binding['recipe'], -1)
                    row.update(status='repair_pending', reason=wait)
                    continue
                usage = {p.name for p in (target / 'Repairs' / 'Usage').glob('*.json')}
                charge = dict(job=job, started=time.time(), reserved=CALLS_PER_ATTEMPT, calls=None, **choice)
                budget.append(charge)
                atomic(budget_path, budget)
                sent = True
                try:
                    dispatch(dispatch_cfg, binding, own + 1, marker, store / 'GapRepairDispatch.log', permitted)
                except (OSError, ValueError, subprocess.SubprocessError) as error:
                    wait = str(error)
                    raise
                finally:
                    charge['calls'] = calls(target / 'Repairs', usage, charge['started'], charge)
                    atomic(budget_path, budget)
                    # the dispatcher takes back a run that the provider refused or that never started
                    if own_runs(target, binding['recipe']) == own:
                        charge_recipe(registry, binding['recipe'], -1)
                result = link(cfg, 'collect', job)
                row.update(status=result['status'], reason=result['reason'])
                if charge['calls'] == 0:
                    wait = 'the dispatcher started no model; it needs 6 GiB of free memory'
                wait = hold(registry, [*targets, target], marker) or wait
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
                row.update(status='held', reason=str(error)[-600:])
        if kept and basis(cfg, gap, paths['ranking'], registry) != given:
            kept = {}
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
    parser.add_argument('--config-sha256')
    args = parser.parse_args()
    try:
        print(json.dumps(step(settings(args.config, args.config_sha256))))
        return 0
    except (Busy, OSError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.SubprocessError) as error:
        print('gap model repair refused: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
