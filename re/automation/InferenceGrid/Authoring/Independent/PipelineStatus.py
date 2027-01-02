# SPDX-License-Identifier: MIT
"""Inspect the gap pipeline register and a retained controller without launching work."""
import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
AUTOMATION = HERE.parents[2]
sys.path.insert(0, str(AUTOMATION))
from Processes import process_start
from Artifacts import Artifacts
from Records import digest
import GapProgress

REGISTER = ROOT / 're/automation/Planning/GapPipeline.json'
STATES = {'live_in_tree', 'implemented_disconnected', 'draft', 'missing',
          'blocked_on_windows', 'blocked_on_solidworks', 'blocked_on_evidence'}
# A live supervisor publishes every 20 seconds, or later while it verifies a large store.
QUIET_SECONDS = 180


def source_path(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError('missing or unsafe repository file: ' + str(value))
    return path


def validate(path):
    register = json.loads(path.read_bytes())
    if register.get('schema_version') != 1 or not isinstance(register.get('items'), list):
        raise ValueError('invalid register schema')
    problems, trees, ids = [], {}, set()
    def tree(name):
        if name not in trees:
            trees[name] = ast.parse(source_path(name).read_text(encoding='utf-8-sig'), filename=name)
        return trees[name]
    for item in register['items']:
        ident = item.get('id')
        if not isinstance(ident, str) or not ident or ident in ids:
            problems.append('missing or duplicate item id: ' + str(ident))
        ids.add(ident)
        for key in ('owner', 'scope', 'delivery', 'acceptance_check', 'evidence', 'next_action',
                    'inputs', 'outputs', 'exit_codes', 'revision_checks', 'resume'):
            if not item.get(key):
                problems.append(f'{ident}: missing {key}')
        if item.get('state') not in STATES:
            problems.append(f'{ident}: invalid state')
        try:
            for name in item['files']:
                source_path(name)
            for spec in item['functions']:
                nodes = ast.walk(tree(spec['path']))
                if not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == spec['name'] for n in nodes):
                    problems.append(f"{ident}: missing function {spec['path']}:{spec['name']}")
            for edge in item['callers']:
                nodes = list(ast.walk(tree(edge['path'])))
                if edge.get('scope'):
                    scopes = [node for node in nodes if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                              and node.name == edge['scope']]
                    if len(scopes) != 1:
                        problems.append(f"{ident}: caller scope missing or ambiguous {edge['path']}:{edge['scope']}")
                        continue
                    nodes = list(ast.walk(scopes[0]))
                if 'call' in edge:
                    name = edge['call']
                    found = any(isinstance(n, ast.Call) and
                                ((isinstance(n.func, ast.Name) and n.func.id == name) or
                                 (isinstance(n.func, ast.Attribute) and n.func.attr == name)) for n in nodes)
                    modules = {Path(f['path']).stem for f in item['functions'] if f['name'] == name}
                    if modules:
                        found = found and any(isinstance(n, ast.ImportFrom) and n.module and
                                              n.module.split('.')[-1] in modules and
                                              any(alias.name == name for alias in n.names) for n in nodes)
                else:
                    name = edge['literal']
                    found = any(isinstance(n, ast.Constant) and isinstance(n.value, str) and name in n.value for n in nodes)
                    if edge.get('launch'):
                        found = found and any(isinstance(n, ast.Call) and
                                              ((isinstance(n.func, ast.Name) and n.func.id == edge['launch']) or
                                               (isinstance(n.func, ast.Attribute) and n.func.attr == edge['launch']))
                                              for n in nodes)
                if not found:
                    problems.append(f"{ident}: caller reference missing {edge['path']}:{name}")
        except (OSError, ValueError, SyntaxError, KeyError, TypeError) as exc:
            problems.append(f'{ident}: {exc}')
    for item in register['items']:
        for dep in item.get('dependencies', []):
            if dep not in ids:
                problems.append(f"{item.get('id')}: missing dependency {dep}")
    return register, problems


def load_json(path):
    value = json.loads(Path(path).read_bytes())
    if not isinstance(value, dict):
        raise ValueError(f'{path}: expected JSON object')
    return value


def sessions(store, *, results=False):
    database = store / 'ledger.sqlite3'
    if not database.is_file() or database.is_symlink():
        raise ValueError('controller ledger missing or unsafe')
    with sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True, timeout=.25) as db:
        db.row_factory = sqlite3.Row
        query = ('SELECT s.*, j.state AS job_state, j.result AS result_pin FROM gap_sessions s JOIN jobs j ON j.id=s.job'
                 if results else 'SELECT * FROM gap_sessions')
        rows = db.execute(query).fetchall()
        return {row['job']: dict(row) for row in rows}


def unknown_investigations():
    return dict(completed_investigations=None, resolved_records=None, original_gaps_closed=None)


def pinned_json(path, pin):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError('report evidence changed')
    return json.loads(raw)


def verified_decision(item, session):
    result = json.loads(session['result'])
    if (result['job'] != item['id'] or result['outcome'] != 'completed'
            or digest(result) != session['result_pin']):
        raise ValueError('unbound result')
    evidence, = [e for e in result['evidence'] if Path(e['path']).name == 'Decision.json']
    report = pinned_json(evidence['path'], evidence['sha256'])
    if (report['schema_version'] != 1 or report['gap'] != item['gap'] or report['decision'] != item['decision']
            or report['reader_revision'] != item['pins']['reader_revision'] or report['refused'] != []
            or report['capture_authorized'] is not False):
        raise ValueError('decision does not match the investigation')
    return report


def decision_records(item, report, ranked):
    if report['status'] == 'unused' and report['gap_status'] == 'set_aside' and item['decision'] == 'read_folder_record':
        return set()
    if report['status'] != 'resolved' or report['gap_status'] != 'open':
        raise ValueError('no supported decision outcome')
    finding = report['finding']
    records = set()
    for row in finding['records']:
        if item['decision'] == 'identify_class':
            valid = isinstance(finding['native_class'], str) and finding['native_class'] and row['native_class'] == finding['native_class']
        elif item['decision'] == 'design_decision':
            valid = finding['selector']['proven'] is True and isinstance(row['recipes'], list) and len(row['recipes']) == 1 and row['recipes'][0] in finding['candidates']
        elif item['decision'] == 'missing_primitive':
            valid = row['role'] in ('target', 'supporting') and row['recipe']
        else:
            valid = False
        if not valid or not isinstance(row['feature'], str) or not row['feature']:
            raise ValueError('missing record proof')
        records.add((row['sha256'], row['feature']))
    expected = {(pin, feature) for pin in ranked['usable_sources'] for feature in ranked['sources'][pin]['features']}
    if not records or records != expected or set(report['sources']) != {pin for pin, _ in records}:
        raise ValueError('record roster differs from the ranking')
    return records


def investigation_counts(paths, items, before, verified):
    count = verified['discovery']['verified_results']
    totals = dict(completed_investigations=count, resolved_records=None, original_gaps_closed=None)
    if not count:
        return totals
    try:
        after = sessions(paths['store'], results=True)
        ranking = pinned_json(paths['ranking'], verified['snapshot']['ranking_sha256'])
        withdrawn = {row['id'] for row in verified['blocked'] if row['state'] == 'evidence_changed'}
        completed = [item for item in items if item['id'] not in withdrawn
                     and after.get(item['id'], {}).get('job_state') == 'completed']
        if len(completed) != count or any(before.get(i['id']) != after[i['id']] for i in completed):
            return totals
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError):
        return totals
    records, unknown, open_or_set_aside = set(), 0, set()
    for item in completed:
        try:
            report = verified_decision(item, after[item['id']])
            if report['gap_status'] in ('open', 'set_aside'):
                open_or_set_aside.add(item['id'])
            records.update(decision_records(item, report, ranking['ranked'][item['rank']]))
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError):
            unknown += 1
    totals.update(investigations_without_record_proof=unknown, confirmed_resolved_records=len(records))
    if not unknown:
        totals['resolved_records'] = len(records)
    if len(open_or_set_aside) == count:
        totals['original_gaps_closed'] = 0
    return totals


def identity(pid, started):
    """Only a measured mismatch or confirmed exit disproves an identity."""
    if type(pid) is not int or pid <= 1 or not isinstance(started, str) or not started:
        return None
    try:
        measured = process_start(pid, live=True)
        if measured is not None:
            return measured == started
        if sys.platform == 'win32':
            return False
        # A missing /proc stamp can also mean access or decoding failed.
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
    except (OSError, ValueError, OverflowError):
        return None
    return None


def current_running(report, session_rows):
    live, uncertain = [], []
    for item in report.get('running', []):
        row = session_rows.get(item.get('id'), {})
        if row.get('phase') not in (None, 'settled', 'published') and identity(row.get('pid'), row.get('process_start')):
            live.append(dict(item, pid=row['pid']))
        else:
            uncertain.append(dict(item, reason='recorded worker is dead or identity cannot be verified; reconcile before retry'))
    return live, uncertain


def queue_depth(store, selection, snapshot, blocked, uncertain):
    if not selection['decisions'] and snapshot is None:
        return {}
    stages = {decision['gap']: decision.get('stage') or 'unknown' for decision in selection['decisions']}
    pin = digest({'ranking': snapshot['ranking_sha256'], 'selection': snapshot['selection_sha256']})
    database = (store / 'ledger.sqlite3').resolve()
    with sqlite3.connect(database.as_uri() + '?mode=ro', uri=True, timeout=.25) as db:
        jobs = dict(db.execute("SELECT id, state FROM jobs WHERE kind LIKE 'gap.%'"))
        by_id = {job: GapProgress.RULE if decision == GapProgress.RULE else stages.get(json.loads(identity)['gap'], 'unknown')
                 for job, decision, identity in db.execute('SELECT id, decision, identity FROM gap_items WHERE snapshot=?', (pin,))}
    stale = {row['id'] for row in uncertain}
    blocked_states = {row['id']: row.get('state') for row in blocked}
    counts = {}
    for job, stage in by_id.items():
        state = ('unknown_stale_running' if job in stale else
                 blocked_states.get(job) or jobs.get(job, 'waiting_owner'))
        stage_counts = counts.setdefault(stage, Counter())
        stage_counts[state] += 1
    return {stage: dict(states) for stage, states in counts.items()}


def supervisor_status(path):
    if not path:
        return {'state': 'unknown', 'reason': 'supervisor status not supplied'}
    status = load_json(path)
    attempts_path = Path(path).parent / 'Attempts.json'
    attempts = load_json(attempts_path) if attempts_path.is_file() else {}
    workers = {}
    for name, item in status.get('workers', {}).items():
        if not isinstance(item, dict):
            workers[name] = {'state': 'unknown (identity not verified)'}
            continue
        state = item.get('state', 'unknown')
        if state in ('running', 'starting', 'active'):
            record = item if item.get('start') else attempts.get(name, {})
            state = ('running' if isinstance(record, dict) and item.get('pid') == record.get('pid') and
                     identity(record.get('pid'), record.get('start')) else 'unknown (identity not verified)')
        workers[name] = {'state': state, 'summary': item.get('summary'), 'detail': item.get('detail')}
    updated = status.get('updated')
    quiet = time.time() - updated if isinstance(updated, (int, float)) else None
    if status.get('status') == 'stopped':
        state = 'stopped'
    elif not status.get('start'):
        state = 'unknown (supervisor identity not recorded)'
    elif (verified := identity(status.get('pid'), status['start'])) is None:
        state = 'unknown (supervisor identity not verified)'
    elif not verified:
        state = 'not running'
    elif quiet is None or quiet > QUIET_SECONDS:
        state = 'unknown (process is alive but does not publish)'
    else:
        state = 'running'
    return {'state': state, 'seconds_since_update': None if quiet is None else round(quiet),
            'workers': workers, 'evidence': str(path), 'attempts_evidence': str(attempts_path) if attempts_path.is_file() else None}


def collect(config, store, supervisor, exposure):
    info = {'status': 'unknown', 'running': [], 'last_verified_progress': None,
            'queue_by_stage': 'unknown', 'blocked': [], 'next_action': 'unknown',
            'discovery': 'unknown', 'accepted_capabilities': 0,
            'accepted_note': 'no capability acceptance gate verified; independent rule qualification is not native acceptance',
            'exposure': 'unknown (no exposure report supplied)', 'native_acceptance': 'not_established'}
    selection = None
    report = None
    if config:
        raw = load_json(config)
        if isinstance(raw.get('store'), str) and Path(raw['store']).is_absolute():
            store = Path(raw['store']).resolve()
        try:
            if 'intake' in raw:
                state = GapProgress.GapIntake.settings(raw['intake'])[1]
                info['intake'] = {'held': GapProgress.GapIntake.load(state / 'Current.json').get('held', {}),
                                  'failure': GapProgress.GapIntake.load(state / 'Failure.json') or None}
            cfg, paths, items, _, _ = GapProgress.reported(config)
            store = paths['store']
            if 'intake' in cfg:
                info['intake_changed_since_batch'] = GapProgress.GapIntake.pending(cfg['intake'])
            if info.get('intake_changed_since_batch'):
                info['reason'] = 'intake changed since the ranked batch; wake the controller before choosing work'
            elif not (store / 'ledger.sqlite3').is_file():
                info['reason'] = 'controller store not initialized; wake is required before current status'
            else:
                selection = load_json(paths['selection'])
                session_rows = sessions(store, results=True)
                verified = GapProgress.status(store, items, cfg['workers'], paths['stop_marker'])
                if 'intake' in cfg:
                    state = GapProgress.GapIntake.settings(cfg['intake'])[1]
                    current = GapProgress.GapIntake.load(state / 'Current.json')
                    failure = GapProgress.GapIntake.load(state / 'Failure.json')
                    info['intake'] = {'held': current.get('held', {}), 'isolated': current.get('isolated', {}), 'failure': failure or None}
                    if failure or current.get('batch') != paths['selection'].parent.name:
                        info['intake_changed_since_batch'] = True
                        raise GapProgress.EmptyIntake('intake changed during verification; refresh status')
                report = verified
                info.update(report)
                info['source'] = 'current controller verification'
                info['investigations'] = investigation_counts(paths, items, session_rows, verified)
        except GapProgress.EmptyIntake as exc:
            info.update(reason=str(exc), work_state='waiting')
        except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error) as exc:
            info['reason'] = str(exc)
    elif store:
        store = Path(store)
        session_rows = sessions(store)
        report_path = store / 'GapProgress.json'
        report = load_json(report_path)
        info.update(report)
        info['source'] = 'cached report; progress and queue freshness unknown'
        info['status'] = 'unknown (cached report; current status not verified)'
        info['last_verified_progress'] = None
        info['discovery'] = 'unknown (cached results not reverified)'
        snapshot = report.get('snapshot') or {}
        try:
            artifacts = Artifacts(store, create=False)
            pin = snapshot['selection_sha256']
            artifacts.verify(pin)
            selection = load_json(artifacts.path(pin))
        except (KeyError, OSError, ValueError, TypeError):
            selection = None
    else:
        info['reason'] = 'no config or store supplied'
    if report is not None:
        live, uncertain = current_running(report, session_rows)
        info['running'] = live
        info['blocked'] = list(report.get('blocked', [])) + uncertain
        if uncertain:
            info['status'] = 'unknown (stale running record; recovery needed)'
        if selection:
            by_gap = {row['gap']: row for row in selection.get('decisions', [])}
            for row in info['blocked'] + live + ([info['last_verified_progress']] if info.get('last_verified_progress') else []):
                detail = by_gap.get(row.get('gap'), {})
                row['stage'] = detail.get('stage', 'unknown')
                row['typed_owner'] = detail.get('owner') or 'unknown'
                row['owner'] = 'unknown (no accountable owner recorded)'
                row['next'] = row.get('next') or detail.get('next') or 'unknown'
            info['queue_by_stage'] = {'states': queue_depth(store, selection, report['snapshot'], info['blocked'], uncertain),
                                      'note': 'ledger states, including held and completed; not all queued items are eligible'}
    info['accepted_capabilities'] = 0
    info['accepted_note'] = 'no capability acceptance gate verified; independent rule qualification is not native acceptance'
    if info.get('source') == 'current controller verification':
        if info.get('status') == 'stopped':
            info['work_state'] = 'stopped'
        elif info.get('running') or info.get('status') == 'ready':
            info['work_state'] = 'eligible_or_running'
        elif info.get('status') == 'waiting':
            condition = (info.get('wait') or {}).get('condition', '')
            info['work_state'] = ('no_eligible_work' if condition.startswith(('no eligible offline action',
                                      'offline work is finished')) else 'waiting')
        else:
            info['work_state'] = 'unknown'
    else:
        info.setdefault('work_state', 'unknown')
    if info['status'] != 'ready':
        info['next_action'] = None
    if str(info['status']).startswith('unknown'):
        info.pop('wait', None)
    info['complete'] = False
    info['completion_reason'] = 'no pipeline completion or native acceptance gate has been established'
    try:
        info['supervisor'] = supervisor_status(supervisor)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        info['supervisor'] = {'state': 'unknown', 'reason': str(exc)}
    if exposure:
        try:
            frozen = load_json(exposure)
            info['exposure'] = {'recorded_status': frozen.get('status', 'unknown'),
                                'held': frozen.get('held', 'unknown'),
                                'evidence': str(exposure), 'freshness': 'not reverified'}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            info['exposure'] = {'state': 'unknown', 'reason': str(exc)}
    if store:
        info['store'] = str(store)
    if info.get('source') != 'current controller verification':
        info['investigations'] = unknown_investigations()
    return info


def model_calls(store):
    from GapCostReport import snapshot
    if not store:
        return dict(status='unknown', reason='no controller store')
    root = Path(store).resolve(strict=True)
    if not (root / 'GapRepairBudget.json').is_file():
        return dict(status='unknown', reason='no reservation ledger')
    report = snapshot(root, {})
    rows = report['reservations']
    settled = sum(row['calls'] for row in rows if 'hold' not in row)
    held = sum(row['conservative_calls'] for row in rows if 'hold' in row)
    return dict(status=report['status'], ledger_settled_calls=sum(row['calls'] or 0 for row in rows),
                ledger_reserved_calls=sum(row['reserved'] for row in rows if row['calls'] is None),
                reconciled_calls=settled, conservative_held_calls=held,
                unresolved_reservations=sum('hold' in row for row in rows),
                unmatched_logs=len(report['unmatched_logs']), budget_sha256=report['budget_sha256'],
                actual_usd=None, scope='whole controller store')


def hold_groups(rows):
    counts = Counter((str(row.get('decision', 'unknown')), str(row.get('reason') or 'unknown')) for row in rows)
    return [dict(decision=decision, reason=reason, count=count)
            for (decision, reason), count in counts.most_common()]


def whole_part(args, info, problems):
    from WholePartEvidence import assess, ERRORS, require
    report = assess(args.whole_part, args.owner_sha256, args.revision)
    info['whole_part'] = report
    info['complete'] = False
    if problems:
        report['blockers']['register'] = 'repair the pipeline register before acceptance'
    if args.config:
        try:
            cfg, paths, items, pins, _ = GapProgress.reported(args.config)
            require(info.get('store') == str(paths['store']) and not paths['stop_marker'].exists()
                    and paths['selection'].parent.name == GapProgress.GapIntake.survey(cfg['intake'])['key'],
                    'controller or intake batch changed')
            require(info.get('source') == 'current controller verification' and info['status'] == 'waiting'
                    and not info['running'] and not info['blocked'] and not items
                    and not info.get('intake_changed_since_batch'), 'controller is stale or has unresolved work')
            now = GapProgress.GapIntake.survey(cfg['intake'])
            batch = 'parts' in report
            expected = set(report['parts']) if batch else {report['identity']['source_sha256']}
            ranking = report['ranking_sha256'] if batch else report['audits']['regression']['after']['sha256']
            require(not now['held'] and not info['intake'].get('isolated') and len(now['files']) == len(expected) and set(now['files'].values()) == expected
                    and pins['ranking'] == ranking
                    and pins['reader_revision'] == args.revision
                    and now['runner']['reader']['revision'] == args.revision
                    and not GapProgress.GapIntake.pending(cfg['intake']), 'require a matching fresh part intake')
            require(GapProgress.reported(args.config)[3] == pins, 'controller pins changed during assessment')
            report['controller'] = pins
        except ERRORS + (sqlite3.Error, GapProgress.EmptyIntake) as error:
            report['blockers']['controller'] = str(error)
    report['complete'] = report['complete'] and not report['blockers']
    if not report['complete']:
        report.pop('verified_closures', None)
    if args.config:
        info['complete'] = report['complete']
        if info['complete']:
            info['investigations']['original_gaps_closed'] = report['verified_closures']['original_gaps_closed']
            info['accepted_note'] = 'only the pinned parts are accepted'
            info.update(native_acceptance='verified_for_pinned_parts' if batch else 'verified_for_pinned_part', completion_reason='all part requirements verified',
                        wait=None, next_action=None, work_state='complete', status='complete')
        else:
            info['completion_reason'] = 'whole-part evidence blocked'
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--config', type=Path, help='trusted GapProgress configuration')
    source.add_argument('--store', type=Path, help='existing GapProgress store (cached progress only)')
    parser.add_argument('--supervisor', type=Path, help='optional Supervisor.json')
    parser.add_argument('--exposure', type=Path, help='optional independent gate or freeze report')
    parser.add_argument('--register', type=Path, default=REGISTER)
    parser.add_argument('--limit', type=int, default=12, help='maximum blocked entries shown in text')
    parser.add_argument('--model-calls', action='store_true', help='reconcile reservations against local usage records and logs')
    parser.add_argument('--json', action='store_true', help='print full machine-readable report')
    parser.add_argument('--whole-part', type=Path, help='independently reviewed whole-part manifest')
    parser.add_argument('--owner-sha256', help='manifest digest retained by the independent evidence owner')
    parser.add_argument('--revision', help='expected full Kit revision for whole-part evidence')
    args = parser.parse_args()
    if any((args.whole_part, args.owner_sha256, args.revision)):
        if not all((args.whole_part, args.owner_sha256, args.revision)) or args.store:
            parser.error('whole-part assessment requires --whole-part, --owner-sha256 and --revision; cached stores cannot qualify')
    if args.limit < 0:
        parser.error('--limit must not be negative')
    try:
        register, problems = validate(args.register)
        try:
            info = collect(args.config, args.store, args.supervisor, args.exposure)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error) as exc:
            info = {'status': 'unknown', 'reason': str(exc), 'running': [], 'last_verified_progress': None,
                    'queue_by_stage': 'unknown', 'blocked': [], 'next_action': 'unknown', 'discovery': 'unknown',
                    'accepted_capabilities': 0, 'exposure': 'unknown', 'supervisor': {'state': 'unknown'},
                    'native_acceptance': 'not_established'}
            info['investigations'] = unknown_investigations()
        info['hold_groups'] = hold_groups(info.get('blocked', []))
        if args.model_calls:
            try:
                info['model_calls'] = model_calls(info.get('store'))
            except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError, RecursionError) as error:
                info['model_calls'] = dict(status='unknown', reason=type(error).__name__)
        if args.whole_part:
            report = whole_part(args, info, problems)
            if args.json:
                print(json.dumps(info if args.config else report, indent=2, ensure_ascii=False))
            else:
                print('All part requirements verified:', report['complete'])
                print(json.dumps(report, indent=2, ensure_ascii=False))
            return 1 if problems else 0 if report['complete'] else 3
        result = {'register': {'path': str(args.register), 'items': len(register['items']), 'errors': problems}, 'pipeline': info}
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"Register: {len(register['items'])} items, {len(problems)} validation errors")
            for problem in problems:
                print('  ERROR:', problem)
            print('Status:', info.get('status', 'unknown'), '|', info.get('reason') or info.get('source', 'unknown'))
            print('Work state:', info.get('work_state', 'unknown'), '| complete:', info.get('complete', False))
            print('Running:', json.dumps(info.get('running', []), ensure_ascii=False))
            print('Last verified progress:', json.dumps(info.get('last_verified_progress'), ensure_ascii=False))
            print('Queue by stage:', json.dumps(info.get('queue_by_stage', 'unknown'), ensure_ascii=False))
            print('Discovery:', json.dumps(info.get('discovery', 'unknown')), '| accepted capabilities:', info['accepted_capabilities'])
            print('Verified investigations:', ' | '.join(key.replace('_', ' ') + ': ' + (str(value) if value is not None else 'unknown')
                                                          for key, value in info['investigations'].items()))
            print('Exposure:', json.dumps(info.get('exposure', 'unknown'), ensure_ascii=False))
            print('Supervisor:', json.dumps(info.get('supervisor', {'state': 'unknown'}), ensure_ascii=False))
            if args.model_calls:
                print('Model calls:', json.dumps(info['model_calls']))
            for group in info['hold_groups'][:args.limit]:
                print('Hold group:', group['count'], group['decision'], json.dumps(group['reason'], ensure_ascii=False))
            blocked = info.get('blocked', [])
            print(f'Blocked: {len(blocked)} (showing {min(len(blocked), args.limit)})')
            for row in blocked[:args.limit]:
                print(' ', json.dumps({k: row.get(k, 'unknown') for k in ('rank', 'stage', 'owner', 'typed_owner', 'reason', 'attempts', 'next', 'evidence_paths')}, ensure_ascii=False))
            print('Next action:', json.dumps(info.get('next_action') or info.get('wait') or 'unknown', ensure_ascii=False))
            print('Native acceptance: not established')
        return 1 if problems else 3 if str(info.get('status', 'unknown')).startswith('unknown') else 0
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as exc:
        print('pipeline status refused:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
