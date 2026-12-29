# SPDX-License-Identifier: MIT
"""One supervisor wake of revision-bound, offline gap work."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
AUTOMATION = HERE.parents[2]
sys.path.insert(0, str(AUTOMATION))
from Ledger import Ledger
from Processes import finish_process, group_running, process_start, start_process, stop_orphan
from Records import StaleLease, canonical, digest
sys.path.insert(0, str(Path(__file__).resolve().parent))
import GapIntake

SCOPES = {'folder': 'read_folder_record', 'class': 'identify_class'}
OFFLINE = frozenset({'retained_controls', 'investigate_reader', 'repair_tool', 'identify_class',
                     'design_decision', 'missing_primitive', 'incomplete_controls', 'irrelevant_contrast',
                     'retry_infrastructure', 'read_folder_record'})
# A frozen rule can be evaluated on retained evidence while the capture for the same gap still waits for its owner.
RULE = 'offline_rule'
CAPTURE = frozenset({'executable', 'exposure_held'})
RERUNS = 3
# The shared ledger refuses more than 10000 jobs.
KEPT_JOBS = 8000


def gap_identity(decision, ranking, experiments, phase=None, worker=None, rule_key=None, rerun=None, returned=None):
    """Identify work by what it depends on, so an unrelated new part does not repeat finished attempts."""
    recipe = decision.get('recipe')
    result = {'gap': decision['gap'], 'decision': decision['decision'], 'recipe': recipe, 'phase': phase,
            'reader_revision': ranking['reader_revision'], 'rule_sha256': ranking.get('rule_sha256'),
            'sources': sorted(decision['sources']), 'experiment': digest((experiments or {}).get(recipe) or {}),
            'worker': worker, 'evidence': digest({k: decision.get(k) for k in ('stage', 'reason', 'owner', 'field', 'usable_sources')})}
    if phase == RULE and rule_key and rule_key.startswith('stage:'):
        result['rule_key'] = rule_key
    if rerun:
        result['rerun'] = int(rerun)
    if returned:
        result['returned'] = returned
    return result


def reruns(store):
    """The current generation of each attempt that was repeated or forgotten before."""
    database = Path(store) / 'ledger.sqlite3'
    if not database.is_file():
        return {}
    # Only a writable connection can roll back what a killed writer left behind.
    db = sqlite3.connect(database.resolve().as_uri() + '?mode=rw', uri=True, timeout=30)
    try:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='gap_reruns'").fetchone():
            return {}
        return dict(db.execute('SELECT base,count FROM gap_reruns'))
    finally:
        db.close()


class EmptyIntake(ValueError):
    pass


def read(path):
    return json.loads(Path(path).read_bytes())


def hash_file(path):
    h = sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def atomic(path, value):
    path = Path(path)
    temporary = path.with_name('.' + path.name + '.' + str(os.getpid()) + '.tmp')
    with temporary.open('w', encoding='utf-8') as target:
        json.dump(value, target, indent=2, sort_keys=True, ensure_ascii=False)
        target.write('\n')
        target.flush()
        os.fsync(target.fileno())
    try:
        for attempt in range(10):
            try:
                os.replace(temporary, path)
                break
            except OSError as error:
                # Windows denies access, not sharing, when another process has the target open
                if getattr(error, 'winerror', None) not in (5, 32, 33):
                    raise
                if attempt == 9:
                    raise OSError(f'could not publish {path}: file remained locked after 10 attempts') from error
                time.sleep(.05 * (attempt + 1))
    finally:
        temporary.unlink(missing_ok=True)


def job_directory(parent, job, *, create=False, fresh=False):
    parent = Path(parent)
    legacy = parent / job
    if legacy.exists():
        if fresh:
            raise FileExistsError(f'job output already exists: {legacy}')
        return legacy
    short = parent / job[:24]
    created = False
    # An interrupted creation can only leave an empty folder, which carries no evidence.
    if short.is_dir() and not any(short.iterdir()):
        short.rmdir()
    if create and not short.exists():
        parent.mkdir(parents=True, exist_ok=True)
        staging = parent / ('.' + job[:24] + '.' + str(os.getpid()))
        staging.mkdir(exist_ok=True)
        (staging / 'identity.json').write_text(json.dumps({'job': job}) + '\n', encoding='utf-8')
        try:
            os.rename(staging, short)
            created = True
        except OSError:
            (staging / 'identity.json').unlink()
            staging.rmdir()
            if not short.exists():
                raise
    if short.exists() and read(short / 'identity.json') != {'job': job}:
        raise ValueError(f'job directory identity collision: {short}')
    if fresh and not created:
        raise FileExistsError(f'job output already exists: {short}')
    return short


def record_decision_identity(folder, job, basis, worker_inputs):
    fingerprint, dependencies = worker_inputs
    manifest = {'job': job, 'basis': basis, 'fingerprint': fingerprint, 'dependencies': dependencies}
    if 'gap-' + digest(basis) != job or digest(worker_inputs) != basis['worker']:
        raise ValueError('scheduled decision does not match the worker inputs')
    path = folder / 'DecisionManifest.json'
    if path.exists() or path.is_symlink():
        if path.is_symlink() or read(path) != manifest:
            raise ValueError(f'attempt identity differs from the scheduled decision: {path}')
        return
    atomic(path, manifest)


def worker_pins(cfg, *, worker_inputs=None):
    """A changed command, script or argument file is different work, even for the same gap."""
    named = [(k, v) for k, v in cfg['workers'].items()] + [((RULE, k), v) for k, v in cfg.get('rule_workers', {}).items()]
    # Decisions share one command, and reading every retained save takes seconds.
    known = {command: [GapIntake.fingerprint(command, folders=False), GapIntake.dependencies(command)]
             for command in {tuple(v) for _, v in named}}
    if worker_inputs is not None:
        worker_inputs.update(known)
    by_command = {command: digest(parts) for command, parts in known.items()}
    pins = {k: by_command[tuple(v)] for k, v in named}
    if cfg.get('experiments'):
        import ExperimentQueue
        state = ExperimentQueue.signal(cfg)
        return pins | ({'experiments': state} if state else {})
    return pins


def rule_worker(decision, rules):
    if decision['decision'] in CAPTURE and decision.get('recipe') in rules:
        return decision['recipe']
    key = 'stage:' + str(decision.get('stage'))
    if decision['decision'] in OFFLINE | CAPTURE and decision.get('usable_sources') and key in rules:
        return key
    return None


def reported(config_path):
    """Inputs for a report. A failed intake must not present the batch before it as current."""
    result = inputs(config_path)
    if 'intake' in result[0]:
        failure = GapIntake.load(GapIntake.settings(result[0]['intake'])[1] / 'Failure.json')
        if failure:
            raise EmptyIntake('intake step failed: ' + failure['reason'])
    return result


def check_scoped_command(argv):
    args = argv[1:]
    while args and args[0] in ('-B', '-I', '-IB', '-X'):
        if args[:2] == ['-X', 'utf8']:
            args = args[2:]
        elif args[0] == '-X':
            raise ValueError('unsupported scoped worker interpreter option')
        else:
            args = args[1:]
    if not args or not Path(args[0]).is_absolute() or Path(args[0]).suffix != '.py' or not Path(args[0]).is_file():
        raise ValueError('scoped plan requires an absolute Python script path')
    for index, value in enumerate(args[1:], 1):
        if value in ('--reader-root', '--output', '--intake', '--captures', '--exposure-store'):
            if index + 1 == len(args) or not Path(args[index + 1]).is_absolute():
                raise ValueError('scoped worker paths must be absolute')
        if value.startswith('--') and '=' in value:
            raise ValueError('supply scoped worker option values as separate arguments')


def inputs(config_path, *, worker_inputs=None, scope=None):
    config_path = Path(config_path).resolve(strict=True)
    config_bytes = config_path.read_bytes()
    cfg = json.loads(config_bytes)
    required = {'store', 'stop_marker', 'workers'}
    sources = {'intake'} if isinstance(cfg, dict) and 'intake' in cfg else {'selection', 'ranking'}
    if (not isinstance(cfg, dict) or not required | sources <= cfg.keys()
            or cfg.keys() - required - sources - {'timeout_seconds', 'rule_workers', 'experiments'}):
        raise ValueError('invalid gap progress configuration')
    workers = cfg['workers']
    if not isinstance(workers, dict) or not set(workers) <= OFFLINE:
        raise ValueError('workers must name offline decisions only')
    if scope and (set(workers) != {SCOPES[scope]}
                        or {'intake', 'experiments', 'rule_workers'} & cfg.keys()):
        raise ValueError('use a fixed selection and ranking with only the scoped worker')
    given = ('store', 'stop_marker') + (() if 'intake' in cfg else ('selection', 'ranking'))
    if any(not isinstance(cfg[k], str) or not Path(cfg[k]).is_absolute() for k in given):
        raise ValueError('all configured paths must be absolute')
    paths = {k: Path(cfg[k]).resolve() for k in given}
    if 'intake' in cfg:
        batch = GapIntake.current(GapIntake.settings(cfg['intake'])[1])
        if batch is None:
            raise EmptyIntake('intake has no ranked batch yet')
        paths.update(selection=batch / 'Selection.json', ranking=batch / 'Ranking.json')
    rules = cfg.get('rule_workers', {})
    if not isinstance(rules, dict) or any(not isinstance(k, str) or not k for k in rules):
        raise ValueError('rule_workers must map a recipe or stage to an offline command')
    for argv in (*workers.values(), *rules.values()):
        if not isinstance(argv, list) or not argv or any(not isinstance(v, str) or not v for v in argv):
            raise ValueError('each configured worker must be a nonempty argv')
        if not Path(argv[0]).is_absolute():
            raise ValueError('worker executable must be an absolute path')
        if scope:
            check_scoped_command(argv)
    pins = worker_pins(cfg, worker_inputs=worker_inputs)
    timeout = cfg.get('timeout_seconds', 300)
    if type(timeout) is not int or not 1 <= timeout <= 3600:
        raise ValueError('timeout_seconds must be between 1 and 3600')
    selection_bytes = paths['selection'].read_bytes()
    ranking_bytes = paths['ranking'].read_bytes()
    selection, ranking = json.loads(selection_bytes), json.loads(ranking_bytes)
    ranking_hash = sha256(ranking_bytes).hexdigest()
    selection_hash = sha256(selection_bytes).hexdigest()
    snapshot = digest({'ranking': ranking_hash, 'selection': selection_hash})
    if (selection.get('schema_version') != 1 or ranking.get('schema_version') != 1
            or selection.get('capture_authorized') is not False or ranking.get('capture_authorized') is not False
            or selection.get('ranking_sha256') != ranking_hash):
        raise ValueError('selection and ranking are not a matched, unauthorized capture snapshot')
    revision = ranking.get('reader_revision')
    if not isinstance(revision, str) or not revision:
        raise ValueError('ranking lacks a reader revision')
    if 'intake' in cfg and revision != cfg['intake']['reader']['revision']:
        raise EmptyIntake('intake batch predates the configured reader')
    decisions, ranked = selection['decisions'], ranking['ranked']
    if len(decisions) != len(ranked):
        raise ValueError('selection and ranking lengths differ')
    items = []
    seen = set()
    repeated, returned = reruns(paths['store']), {}
    if cfg.get('experiments'):
        import ExperimentQueue
        returned = ExperimentQueue.returned(cfg)
    for index, (decision, gap) in enumerate(zip(decisions, ranked, strict=True)):
        sources = decision['sources']
        if (decision.get('capture_authorized') is not False or decision['gap'] != gap['gap']
                or not isinstance(sources, list) or len(set(sources)) != len(sources)
                or set(sources) != set(gap['sources'])
                or not isinstance(gap.get('usable_sources'), list)
                or decision.get('usable_sources') != gap['usable_sources']
                or not set(gap['usable_sources']) <= set(sources)
                or any(decision.get(k) != gap.get(k) for k in ('stage', 'reason', 'owner', 'files', 'designs', 'blocked'))
                or any(not isinstance(s, str) or len(s) != 64 or set(s) - set('0123456789abcdef') for s in sources)):
            raise ValueError('decision does not match its ranked gap and source hashes')
        phases = [(None, decision['decision'], decision['next'], pins.get(decision['decision']))]
        rule_key = rule_worker(decision, rules)
        if rule_key:
            phases.append((RULE, RULE, 'evaluate the frozen rule on retained evidence; capture stays with its owner',
                           pins[RULE, rule_key]))
        for phase, kind, following, worker in phases:
            basis = gap_identity(decision, ranking, selection.get('experiments'), phase, worker, rule_key)
            base = digest(basis)
            saves, pinned = returned.get(base, (None, None))
            if pinned:
                # The worker pin covers the configured rosters only, so the returned one is named here, with the state of its saves.
                pinned = digest([pinned, GapIntake.retained(rules[rule_key] if phase else workers[decision['decision']], Path(saves))])
                basis = gap_identity(decision, ranking, selection.get('experiments'), phase, worker, rule_key, returned=pinned)
                base = digest(basis)
            if repeated.get(base):
                basis = gap_identity(decision, ranking, selection.get('experiments'), phase, worker, rule_key, repeated[base], pinned)
            identity = digest(basis)
            if identity in seen:
                raise ValueError('duplicate gap identity')
            seen.add(identity)
            items.append({'id': 'gap-' + identity, 'base': base, 'rank': index, 'gap': decision['gap'], 'recipe': decision.get('recipe'),
                          'decision': kind, 'next': following, 'snapshot': snapshot, 'identity': basis, 'returned': saves,
                          'pins': {'ranking_sha256': ranking_hash, 'selection_sha256': selection_hash, 'reader_revision': revision}})
    pin = {'selection': selection_hash, 'ranking': ranking_hash,
           'config': sha256(config_bytes).hexdigest(), 'reader_revision': revision}
    return cfg, paths, items, pin, config_path


def retire(ledger, current, incoming):
    """Forget jobs of earlier rankings: never started ones at once, finished ones only when the ledger fills up.

    Attempt folders and stored objects stay, so a forgotten attempt whose ranking returns gets a new identity and folder.
    """
    ledger.db.execute('CREATE TABLE IF NOT EXISTS gap_reruns (base TEXT PRIMARY KEY, count INTEGER NOT NULL, repeats INTEGER NOT NULL DEFAULT 0)')
    busy = {r[0] for r in ledger.db.execute("SELECT job FROM gap_sessions WHERE phase<>'published'")}
    old = [r for r in ledger.db.execute("SELECT id,state,attempts,length(CAST(definition AS BLOB)) AS size FROM jobs WHERE kind LIKE 'gap.%' ORDER BY created,id")
           if r['id'] not in current and r['id'] not in busy and r['state'] != 'running']
    total = ledger.db.execute('SELECT COUNT(*) FROM jobs').fetchone()[0]
    unused = [r for r in old if not r['attempts'] and r['state'] == 'queued']
    finished = [r for r in old if r['attempts']]
    excess = total - len(unused) + incoming - KEPT_JOBS
    for row in unused + finished:
        if row['attempts'] and excess <= 0:
            break
        known = ledger.db.execute('SELECT identity FROM gap_items WHERE id=?', (row['id'],)).fetchone()
        ledger.db.execute('SAVEPOINT retire')
        try:
            for table, column in (('dependencies', 'job_id'), ('job_inputs', 'job_id'), ('job_resources', 'job_id'), ('dirty', 'job_id'),
                                  ('attempts', 'job_id'), ('gap_sessions', 'job'), ('gap_items', 'id'), ('jobs', 'id')):
                ledger.db.execute(f'DELETE FROM {table} WHERE {column}=?', (row['id'],))
        except sqlite3.IntegrityError:
            # Another part of the controller still refers to this job.
            ledger.db.execute('ROLLBACK TO retire')
            ledger.db.execute('RELEASE retire')
            continue
        ledger.db.execute('RELEASE retire')
        excess -= bool(row['attempts'])
        if row['attempts'] and known:
            identity = json.loads(known['identity'])
            count = (identity.pop('rerun', None) or 0) + 1
            ledger.db.execute('INSERT INTO gap_reruns(base,count) VALUES (?,?) ON CONFLICT(base) DO UPDATE SET count=max(count,excluded.count)', (digest(identity), count))
        ledger.db.execute("UPDATE settings SET value=value-1 WHERE key='job_count'")
        ledger.db.execute("UPDATE settings SET value=value-? WHERE key='definition_bytes'", (row['size'],))


def repeats(ledger, item):
    row = ledger.db.execute('SELECT repeats FROM gap_reruns WHERE base=?', (item['base'],)).fetchone()
    return row[0] if row else 0


def repeat_changed(ledger, items):
    """Give a finished attempt a new, bounded one when the evidence it relied on has changed since."""
    changed = False
    for item in items:
        row = ledger.db.execute("SELECT * FROM jobs WHERE id=? AND state='completed'", (item['id'],)).fetchone()
        if row is None or repeats(ledger, item) >= RERUNS or intact(ledger, row):
            continue
        ledger.db.execute('INSERT INTO gap_reruns VALUES (?,1,1) ON CONFLICT(base) DO UPDATE SET count=count+1,repeats=repeats+1', (item['base'],))
        changed = True
    return changed


def intact(ledger, row):
    try:
        ledger.verify_job(row)
        attempt = json.loads(ledger.db.execute('SELECT pin FROM gap_sessions WHERE job=?', (row['id'],)).fetchone()['pin'])
        ledger.verify_object(attempt['selection'])
        ledger.verify_object(attempt['ranking'])
        verify_result(read(ledger.objects.path(row['result'])), row['id'])
        return True
    except (OSError, ValueError, TypeError, KeyError):
        return False


def initialize(ledger, items):
    ledger.db.execute('CREATE TABLE IF NOT EXISTS gap_items (id TEXT PRIMARY KEY, snapshot TEXT NOT NULL, '
                      'rank INTEGER NOT NULL, decision TEXT NOT NULL, identity TEXT NOT NULL)')
    ledger.db.executemany('INSERT OR REPLACE INTO gap_items VALUES (?,?,?,?,?)',
                          [(item['id'], item['snapshot'], item['rank'], item['decision'], canonical(item['identity']))
                           for item in items])
    ledger.db.execute('CREATE TABLE IF NOT EXISTS gap_sessions (job TEXT PRIMARY KEY, owner_pid INTEGER NOT NULL, '
                      'owner_start TEXT NOT NULL, token TEXT NOT NULL, phase TEXT NOT NULL, '
                      'pid INTEGER, process_start TEXT, job_object TEXT, result TEXT, pin TEXT NOT NULL)')
    specs = [{'id': item['id'], 'kind': 'gap.' + item['id'][4:36] + '.' + item['decision'], 'inputs': {},
              'rule_version': 'gap-progress-v2', 'tool_version': 'gap-progress-v2',
              'options': {}, 'max_attempts': 1,
              'lease_seconds': 3600, 'timeout_seconds': 3600}
             for item in items if item['decision'] in OFFLINE | {RULE}]
    retire(ledger, {item['id'] for item in items}, len(specs))
    if specs:
        ledger.submit_many(specs)


def verify_result(result, job):
    if (not isinstance(result, dict) or set(result) != {'job', 'outcome', 'reason', 'evidence'}
            or result['job'] != job or result['outcome'] not in ('completed', 'waiting_evidence', 'rejected')
            or not isinstance(result['reason'], str) or not 1 <= len(result['reason']) <= 2048
            or not isinstance(result['evidence'], list)):
        raise ValueError('invalid worker result')
    if result['outcome'] == 'completed' and not result['evidence']:
        raise ValueError('completed result requires evidence')
    for evidence in result['evidence']:
        if (not isinstance(evidence, dict) or set(evidence) != {'path', 'sha256'}
                or not Path(evidence['path']).is_absolute()
                or hash_file(evidence['path']) != evidence['sha256']):
            raise ValueError('evidence missing or changed')
    return result


def checkpoint(folder, stage):
    if folder is not None:
        path = Path(folder)
        path.mkdir(parents=True, exist_ok=True)
        (path / stage).write_text('reached', encoding='utf-8')
        while not (path / (stage + '.continue')).exists():
            time.sleep(.05)


def settle(ledger, session, pin):
    result = json.loads(session['result']) if session['result'] else None
    if result is not None:
        try:
            if json.loads(session['pin']) != pin:
                raise ValueError('selection, ranking, reader or settings changed during the attempt')
            ledger.verify_object(pin['selection'])
            ledger.verify_object(pin['ranking'])
            verify_result(result, session['job'])
        except (ValueError, OSError, TypeError, KeyError) as error:
            result = {'job': session['job'], 'outcome': 'waiting_evidence',
                      'reason': 'result invalidated: ' + str(error)[:1900], 'evidence': []}
    else:
        result = {'job': session['job'], 'outcome': 'waiting_evidence',
                  'reason': 'interrupted before a verified result; inspect the attempt before retry', 'evidence': []}
    try:
        ledger.finish(session['job'], session['token'], result['outcome'], None, result['reason'], result_record=result)
    except StaleLease:
        ledger.refresh()
    ledger.db.execute("UPDATE gap_sessions SET phase='settled',result=?,token='' WHERE job=?",
                      (canonical(result), session['job']))


def settlement_pin(session, loaded):
    _, _, items, pin, _ = loaded
    prior = json.loads(session['pin'])
    for scope in SCOPES:
        key = scope + '_plan_sha256'
        if key not in prior:
            continue
        # A different wake can recover this job. Bind its original target, not the new caller's.
        original = next((item for item in items if item['id'] == session['job']), None)
        if original and sum(item['gap'] == original['gap'] for item in items) == 1:
            try:
                current = scoped_plan(original['gap'], loaded, scope)
            except (OSError, ValueError):
                # An unverifiable result must settle as changed without authorizing another launch.
                return pin
            return {**pin, key: current['plan_sha256']}
    return pin


def recover(store, loaded):
    with Ledger(store) as ledger:
        rows = ledger.db.execute("SELECT * FROM gap_sessions WHERE phase<>'published'").fetchall()
        for session in rows:
            if session['phase'] != 'settled':
                if process_start(session['owner_pid'], live=True) == session['owner_start']:
                    return {'condition': 'another gap wake is running', 'resume': 'wake after the recorded process exits'}
                pid, started = session['pid'], session['process_start']
                if pid and started:
                    observed = process_start(pid)
                    if observed == started:
                        if not stop_orphan(pid, started, 2, session['job_object']):
                            raise OSError('orphan worker could not be stopped')
                    elif sys.platform != 'win32' and group_running(pid):
                        raise OSError('orphan group remains but its leader identity cannot be verified')
                settle(ledger, session, settlement_pin(session, loaded))
    return None


def reason(item, row, workers):
    decision = item['decision']
    if decision in CAPTURE:
        return 'native owner admission and capture required; selection does not authorize capture'
    if decision not in OFFLINE | {RULE}:
        return 'decision requires new evidence or an owner: ' + item['next']
    if row and row['state'] in ('waiting_evidence', 'rejected', 'failed'):
        return row['reason'] or 'attempt held for inspection'
    if decision != RULE and decision not in workers:
        return 'configure an allowlisted offline worker for ' + decision
    return None


def status(store, items, workers, stop_marker, busy=None):
    with Ledger(store) as ledger:
        ledger.refresh()
        jobs = {r['id']: dict(r) for r in ledger.db.execute("SELECT * FROM jobs WHERE kind LIKE 'gap.%'")}
        sessions = {r['job']: dict(r) for r in ledger.db.execute('SELECT * FROM gap_sessions')}
        ended = {r['job_id']: r['ended'] for r in ledger.db.execute('SELECT job_id,MAX(ended) AS ended FROM attempts GROUP BY job_id')}
        counts, states, blocked, running, completed, next_item, repeat = Counter(), Counter(), [], [], [], None, None
        for item in items:
            row = jobs.get(item['id'])
            state = row['state'] if row else 'waiting_owner'
            why = reason(item, row, workers)
            if row and row['state'] == 'queued' and why:
                state = 'waiting_configuration'
            counts[item['decision']] += 1
            entry = dict({k: v for k, v in item.items() if k not in ('identity', 'pins', 'base', 'returned')},
                         state=state, attempts=row['attempts'] if row else 0)
            attempt_dir = job_directory(Path(store) / 'gap-attempts', item['id'])
            entry['evidence_paths'] = [str(p) for p in (attempt_dir / 'worker.log', attempt_dir / 'result.json') if p.is_file()]
            if (attempt_dir / 'repair-result.json').is_file():
                repair = read(attempt_dir / 'repair-result.json')
                entry['repair'] = {k: repair.get(k) for k in ('status', 'reason', 'ticket', 'candidate')}
            if row and row['receipt']:
                entry['evidence_paths'].append(str(ledger.objects.path(row['receipt'])))
            session = sessions.get(item['id'])
            if session and session['result']:
                entry['evidence'] = json.loads(session['result']).get('evidence', [])
            if row and row['state'] == 'running':
                running.append(entry)
            elif row and row['state'] == 'completed':
                if intact(ledger, row):
                    completed.append((ended.get(item['id']) or 0, entry))
                else:
                    state = entry['state'] = 'evidence_changed'
                    if repeats(ledger, item) < RERUNS:
                        entry['reason'] = 'completed evidence missing or changed; the next wake repeats it'
                        repeat = repeat or entry
                    else:
                        entry['reason'] = f'completed evidence changed again after {RERUNS} repeats; inspect what changes it'
                    blocked.append(entry)
            elif why:
                entry['reason'] = why
                blocked.append(entry)
            elif state == 'queued' and next_item is None:
                next_item = entry
            states[state] += 1
        # A repeat is a reason to wake, or a drained supervisor would wait for a new part with a withdrawn result.
        next_item = next_item or repeat
        stopped = Path(stop_marker).exists()
        if not busy and next_item and not running:
            count = ledger.db.execute("SELECT COUNT(*) FROM jobs WHERE state='running'").fetchone()[0]
            maximum = ledger.db.execute("SELECT value FROM settings WHERE key='max_running'").fetchone()[0]
            if count >= maximum:
                busy = {'condition': 'controller concurrency limit', 'resume': 'wake after a running controller job settles'}
        if stopped:
            wait = {'condition': 'stop marker exists', 'resume': 'remove the stop marker after owner approval'}
        elif busy or running:
            wait = busy or {'condition': 'an offline attempt is running', 'resume': 'wake after the recorded process exits'}
        elif next_item:
            wait = None
        elif blocked:
            wait = {'condition': 'no eligible offline action; items are held or need a worker or native owner',
                    'resume': 'provide the listed evidence or owner action, configure a worker, or import a new ranking'}
        else:
            wait = {'condition': 'offline work is finished but no capability is qualified',
                    'resume': 'import a new ranking or provide independent qualification evidence'}
        return {'status': 'stopped' if stopped else 'waiting' if wait else 'ready',
                'snapshot': items[0]['pins'] if items else None,
                'wait': wait, 'running': running, 'last_verified_progress': max(completed, key=lambda value: value[0])[1] if completed else None,
                'counts_by_decision': dict(counts), 'counts_by_state': dict(states), 'blocked': blocked,
                'next_action': next_item, 'discovery': {'verified_results': len(completed)},
                'accepted_capabilities': 0, 'native_acceptance': 'not_established'}


def publish(store, items, workers, marker, busy=None):
    report = status(store, items, workers, marker, busy)
    atomic(Path(store) / 'GapProgress.json', report)
    with Ledger(store) as ledger:
        ledger.db.execute("UPDATE gap_sessions SET phase='published' WHERE phase='settled'")
    return report


def wake(config_path, checkpoint_dir=None):
    raw = read(config_path)
    if not isinstance(raw, dict) or 'intake' not in raw:
        return advance(config_path, checkpoint_dir)
    state = GapIntake.settings(raw['intake'])[1]
    store, marker = Path(raw['store']).resolve(), Path(raw['stop_marker']).resolve()
    waiting = lambda condition, resume: {'condition': condition, 'resume': resume}
    try:
        with GapIntake.owner(state):
            try:
                loaded = inputs(config_path)
                cfg, paths, items, pin, _ = loaded
            except EmptyIntake:
                items = []
                with Ledger(store, create=True, max_running=1) as ledger:
                    initialize(ledger, items)
            else:
                # Settle an interrupted attempt against the batch it used before a new batch replaces it.
                busy = prepare(store, loaded)
                if busy:
                    return publish(store, items, cfg['workers'], marker, busy)
            if marker.exists():
                return publish(store, items, raw['workers'], marker)
            try:
                batch = GapIntake.refresh(raw['intake'], atomic)
            except GapIntake.IntakeHeld as error:
                return publish(store, [], raw['workers'], marker, waiting('intake step failed: ' + str(error), 'fix the cause and change the intake, or remove Failure.json from its state folder'))
            if batch is None:
                return publish(store, [], raw['workers'], marker, waiting('intake folder holds no readable part', 'add a part to the intake folder'))
            return advance(config_path, checkpoint_dir)
    except BlockingIOError as error:
        raise ValueError(str(error)) from error


def experiment(config_path, checkpoint_dir=None):
    """One wake, with verified captures given to their gap before it and new requests written after it."""
    cfg = read(config_path)
    if not isinstance(cfg, dict) or not cfg.get('experiments'):
        return wake(config_path, checkpoint_dir)
    import ExperimentQueue
    chosen = ExperimentQueue.settings(cfg)
    if chosen is None or Path(cfg['stop_marker']).exists():
        return wake(config_path, checkpoint_dir)
    with GapIntake.owner(Path(chosen['queue'])):
        fault, outcomes = None, None
        try:
            outcomes = ExperimentQueue.collect(cfg)
        except (OSError, ValueError) as error:
            fault = error
        report = wake(config_path, checkpoint_dir)
        if fault is None and not report['running'] and not Path(cfg['stop_marker']).exists():
            try:
                ExperimentQueue.advance(config_path, report, outcomes, checkpoint_dir and (lambda stage: checkpoint(checkpoint_dir, stage)))
            except EmptyIntake:
                pass
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
                fault = error
    # Other gaps go on. Once they are done, the failed wake makes the supervisor try again.
    if fault is not None and not report['next_action']:
        raise ValueError('experiment queue: ' + str(fault)) from fault
    return report


def prepare(store, loaded):
    _, paths, items, pin, _ = loaded
    with Ledger(store, create=True, max_running=1) as ledger:
        for name in ('selection', 'ranking'):
            if ledger.objects.put_file(paths[name]) != pin[name]:
                raise ValueError(name + ' changed during import')
        initialize(ledger, items)
    return recover(store, loaded)


def scoped_plan(gap, loaded, scope):
    cfg, paths, items, pin, config = loaded
    targets = [item for item in items if item['gap'] == gap]
    if len(targets) != 1 or targets[0]['decision'] != SCOPES[scope]:
        raise ValueError('expected one matching offline scoped decision')
    target = targets[0]
    plan = dict(gap=gap, rank=target['rank'], job=target['id'], worker_sha256=target['identity']['worker'],
                selection_sha256=pin['selection'], ranking_sha256=pin['ranking'], config_sha256=pin['config'],
                reader_revision=pin['reader_revision'], capture_authorized=False)
    if scope == 'class':
        plan['decision'] = SCOPES[scope]
    argv = cfg['workers'][SCOPES[scope]]
    if '--intake' in argv:
        if argv.count('--intake') != 1:
            raise ValueError('expected one scoped intake directory')
        pointer = Path(argv[argv.index('--intake') + 1]) / 'Current.json'
        if pointer.resolve(strict=True) != pointer or not pointer.is_file():
            raise ValueError('expected a canonical scoped intake listing')
        plan['intake_sha256'] = hash_file(pointer)
    binding = dict(plan=plan, config=str(config), store=str(paths['store']), stop_marker=str(paths['stop_marker']))
    return dict(plan, plan_sha256=digest(binding))


def advance(config_path, checkpoint_dir=None, *, target=None, scope=None):
    if (target is None) != (scope is None):
        raise ValueError('scoped dispatch requires both a target and a scope')

    def checked(worker_inputs=None):
        loaded = inputs(config_path, worker_inputs=worker_inputs, scope=scope)
        if target is not None:
            if scoped_plan(target['gap'], loaded, scope) != target:
                raise ValueError('scoped plan changed before dispatch')
        return loaded

    worker_inputs = {}
    loaded = checked(worker_inputs)
    cfg, paths, items, pin, config_path = loaded
    store = paths['store']
    busy = prepare(store, loaded)
    if busy or paths['stop_marker'].exists():
        return publish(store, items, cfg['workers'], paths['stop_marker'], busy)
    with Ledger(store) as ledger:
        changed = target is None and repeat_changed(ledger, items)
    if changed:
        worker_inputs.clear()
        items = inputs(config_path, worker_inputs=worker_inputs)[2]
        with Ledger(store) as ledger:
            initialize(ledger, items)
    publish(store, items, cfg['workers'], paths['stop_marker'])
    if checked()[3] != pin:
        raise ValueError('selection, ranking or settings changed before admission; wake again')
    with Ledger(store) as ledger:
        active = ledger.db.execute("SELECT 1 FROM gap_sessions WHERE phase<>'published'").fetchone()
        if active:
            busy = {'condition': 'another gap wake is running', 'resume': 'wake after the recorded process exits'}
            claim = None
        else:
            ledger.refresh()
            rows = {row['id']: row for row in ledger.db.execute(
                "SELECT id,kind,state FROM jobs WHERE kind LIKE 'gap.%'")}
            chosen = next((rows[item['id']] for item in items
                           if (target is None or item['id'] == target['job'])
                           and (item['decision'] in cfg['workers'] or item['decision'] == RULE) and item['id'] in rows
                           and rows[item['id']]['state'] == 'queued'), None)
            if chosen is None:
                claim = None
            else:
                ledger.pool('gap-progress', [chosen['kind']])
                claim = ledger.claim('gap-progress', 'gap-progress')
                if claim['job'] is None:
                    busy = {'condition': 'controller: ' + claim['reason'],
                            'resume': 'wake after controller capacity or job prerequisites change'}
                    claim = None
            if claim is not None:
                if target is not None and claim['job']['id'] != target['job']:
                    raise ValueError('controller claimed a different scoped job')
                started = process_start(os.getpid(), live=True)
                if not started:
                    raise ValueError('cannot establish wake process identity')
                attempt_pin = {**pin, scope + '_plan_sha256': target['plan_sha256']} if target else pin
                ledger.db.execute('INSERT OR REPLACE INTO gap_sessions '
                                  '(job,owner_pid,owner_start,token,phase,pin) VALUES (?,?,?,?,?,?)',
                                  (claim['job']['id'], os.getpid(), started, claim['lease_token'], 'claimed', canonical(attempt_pin)))
    if claim is None:
        return publish(store, items, cfg['workers'], paths['stop_marker'], busy)
    checkpoint(checkpoint_dir, 'claim')
    job = claim['job']['id']
    item = next(i for i in items if i['id'] == job)
    rule_key = item['identity'].get('rule_key') or item.get('recipe')
    argv = cfg['rule_workers'][rule_key] if item['decision'] == RULE else cfg['workers'][item['decision']]
    folder = job_directory(store / 'gap-attempts', job, create=True)
    result_path = folder / 'result.json'
    result_path.unlink(missing_ok=True)
    from Artifacts import Artifacts
    objects = Artifacts(store)
    env = dict(os.environ, PYTHONUTF8='1', GAP_JOB=job, GAP_COMMAND=json.dumps(argv), GAP_INDEX=str(item['rank']), GAP_PHASE=item['identity']['phase'] or '', GAP_WORKER=item['identity']['worker'] or '', GAP_RULE_KEY=rule_key or '', GAP_RERUN=str(item['identity'].get('rerun') or ''),
               GAP_RETURNED=item['returned'] or '', GAP_RETURNED_PIN=item['identity'].get('returned') or '',
               GAP_SELECTION=str(objects.path(pin['selection'])), GAP_RANKING=str(objects.path(pin['ranking'])),
               GAP_RESULT=str(result_path))
    env.pop('GAP_INTAKE_SHA256', None)
    if target and 'intake_sha256' in target:
        env['GAP_INTAKE_SHA256'] = target['intake_sha256']
    process = None
    gate = None
    started = None
    ended_by = None
    try:
        if item['identity']['phase'] is None and any(
                path.is_absolute() and path.suffix == '.py' and path.resolve().name == 'DecisionWorker.py'
                for path in map(Path, argv)):
            record_decision_identity(folder, job, item['identity'], worker_inputs[tuple(argv)])
        if paths['stop_marker'].exists():
            raise ValueError('stop marker appeared before worker launch')
        with (folder / 'worker.log').open('ab') as log:
            process, gate = start_process(argv, str(config_path.parent), env, log, log)
            started = process_start(process.pid, live=True)
            if not started:
                raise OSError('cannot establish worker process identity')
            with Ledger(store) as ledger:
                ledger.db.execute('UPDATE gap_sessions SET pid=?,process_start=?,job_object=? WHERE job=?',
                                  (process.pid, started, getattr(process, 'job_name', None), job))
            if checked()[3] != pin or paths['stop_marker'].exists():
                raise ValueError('selection, ranking, settings or stop marker changed before launch')
            if sys.platform == 'win32':
                process.resume()
            else:
                os.write(gate, b'x')
                os.close(gate)
                gate = None
            checkpoint(checkpoint_dir, 'started')
            # Fixed once, then measured by a clock that no time correction can move.
            allowed, begun = min(claim['deadline'] - .5 - time.time(), cfg.get('timeout_seconds', 300)), time.monotonic()
            finished = None
            while finished is None:
                finished = finish_process(process)
                if finished is None:
                    if paths['stop_marker'].exists():
                        ended_by = 'the stop marker appeared during the attempt'
                    elif time.monotonic() - begun >= allowed:
                        ended_by = f'offline worker passed its {allowed:.0f} second limit'
                    if ended_by:
                        if not stop_orphan(process.pid, started, 2, getattr(process, 'job_name', None)):
                            raise OSError('worker could not be stopped')
                        finished = finish_process(process)
                        break
                    time.sleep(.1)
        if ended_by:
            raise ValueError(ended_by)
        if not finished or finished['exit_status'] != 0 or finished['signal'] is not None:
            raise ValueError('offline worker did not exit successfully: ' + json.dumps({k: (finished or {}).get(k) for k in ('exit_status', 'signal')}))
        result = verify_result(read(result_path), job)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        result = {'job': job, 'outcome': 'waiting_evidence', 'reason': str(error)[:2048] or type(error).__name__, 'evidence': []}
    finally:
        if gate is not None:
            os.close(gate)
        if process is not None and started and process_start(process.pid, live=True) == started:
            if not stop_orphan(process.pid, started, 2, getattr(process, 'job_name', None)):
                raise OSError('worker could not be stopped')
        if process is not None and sys.platform == 'win32':
            process.close()
    with Ledger(store) as ledger:
        ledger.db.execute("UPDATE gap_sessions SET phase='result',result=? WHERE job=?", (canonical(result), job))
    checkpoint(checkpoint_dir, 'result')
    latest = inputs(config_path, scope=scope)
    current_cfg, current_paths, current_items, _, _ = latest
    with Ledger(store) as ledger:
        session = ledger.db.execute('SELECT * FROM gap_sessions WHERE job=?', (job,)).fetchone()
        settle(ledger, session, settlement_pin(session, latest))
        if current_paths['store'] == store:
            initialize(ledger, current_items)
    checkpoint(checkpoint_dir, 'settlement')
    if current_paths['store'] != store:
        raise ValueError('controller store changed during the attempt; inspect the previous store')
    return publish(store, current_items, current_cfg['workers'], current_paths['stop_marker'])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--checkpoint-dir', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('command', choices=('wake', 'status', 'plan-folder', 'wake-folder', 'plan-class', 'wake-class'))
    parser.add_argument('--gap', action='append')
    parser.add_argument('--plan-sha256', action='append')
    args = parser.parse_args()
    try:
        if '-' in args.command:
            action, scope = args.command.split('-')
            if len(args.gap or []) != 1 or len(args.plan_sha256 or []) != int(action == 'wake'):
                raise ValueError('supply one --gap and, only for a scoped wake, one --plan-sha256')
            report = scoped_plan(args.gap[0], inputs(args.config, scope=scope), scope)
            if action == 'wake':
                if report['plan_sha256'] != args.plan_sha256[0]:
                    raise ValueError('scoped plan does not match the reviewed pin')
                report = advance(args.config, args.checkpoint_dir, target=report, scope=scope)
        elif args.gap or args.plan_sha256:
            raise ValueError('gap and plan options require a scoped command')
        elif args.command == 'wake':
            report = experiment(args.config, args.checkpoint_dir)
        else:
            why = None
            try:
                cfg, paths, items, _, _ = reported(args.config)
            except EmptyIntake as error:
                why = str(error)
                cfg, items = read(args.config), []
                paths = {k: Path(cfg[k]).resolve() for k in ('store', 'stop_marker')}
            with Ledger(paths['store'], create=True, max_running=1) as ledger:
                initialize(ledger, items)
            report = status(paths['store'], items, cfg['workers'], paths['stop_marker'],
                            {'condition': why, 'resume': 'fix the cause if one is named, then wake the controller'} if why else None)
            if 'intake' in cfg:
                # The report describes the last ranked batch, which the folder may already have left behind.
                report['intake_changed_since_batch'] = GapIntake.pending(cfg['intake'])
        print(json.dumps(report, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        print('gap progress refused: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
