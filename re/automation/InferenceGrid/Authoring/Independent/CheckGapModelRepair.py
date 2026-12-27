# SPDX-License-Identifier: MIT
"""Send synthetic gaps through the real repair dispatcher with a local fake provider."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

from CheckGapRepairLink import RECIPE, fixture, link_argv, listing, progress, progress_argv
from GapModelRepair import basis, charge_recipe, dispatch, settings
from GapProgress import AUTOMATION, atomic, hash_file, read
from Processes import process_start, start_process, stop_orphan
from RepairTickets import Publish, Read
from Records import digest

HERE = Path(__file__).resolve().parent
SELF = Path(__file__).resolve()
PYTHON = [sys.executable, '-B']
RULE = 'src/convert/adapters/solidworks/FixtureRule.py'
READER = '''from types import SimpleNamespace


def open_document(raw, **options):
    return SimpleNamespace(feature_timeline=[], sketches=[], parameters=[])
'''
STAGE = '''from pathlib import Path


def ReadResultInputs(scope, recipe, roles, snapshot=None):
    pass


def EvaluateResult(scope, recipe, plan, snapshot):
    import convert.adapters.solidworks as adapter
    fixed = 'True' in (Path(adapter.__file__).parent / 'FixtureRule.py').read_text()
    return dict(status='read' if fixed else 'held', stage='read', reason='fixture stage')
'''


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def run(argv, timeout=600):
    result = subprocess.run(argv, capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    require(result.returncode == 0, result.stderr or result.stdout)
    return result.stdout


def git(repo, *args):
    return run(['git', '-c', 'core.longpaths=true', '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                '-C', str(repo), *args]).strip()


def provider(mode, starts):
    prompt = sys.stdin.read()
    with starts.open('a', encoding='utf-8') as stream:
        stream.write(f'{mode} {os.getpid()}\n')
    model = os.environ['KIT_REPAIR_MODEL']
    if mode != 'silent':
        print(f'repair provider {model} medium requested {model}\nOpenAI Codex v0.0.0\n--------\nworkdir: fixture\nmodel: {model}\n'
              'provider: fake\napproval: never\nreasoning effort: medium\n--------', flush=True)
    if mode == 'unavailable':
        print('ERROR: usage limit reached')
        return 75
    if mode in ('timeout', 'hang'):
        time.sleep(600)
    require('Pinned reader:' in prompt, 'dispatcher did not pass its reader prompt')
    if mode == 'success':
        Path(RULE).write_text('FIXED = True\n', encoding='utf-8')
        Path('ReaderRepairExplanations.json').write_text('{}', encoding='utf-8')
    print('SUMMARY: fix(solidworks): fixture repair')
    if mode != 'silent':
        print('tokens used\n1,500')
        print(json.dumps({'type': 'turn.completed', 'usage': dict(input_tokens=2000, cached_input_tokens=1000, output_tokens=500)}))
    return 0


def template(home, reader_root):
    home.mkdir()
    _, source, registry, _, _, pin = fixture(home, reader_root)
    reader = home / 'reader'
    # The link check replays the full reader; a small one keeps every dispatcher run short here.
    git(reader, 'rm', '-rq', '--sparse', '.')
    for name, text in {'src/convert/__init__.py': READER, 'src/convert/adapters/__init__.py': '',
                       'src/convert/adapters/solidworks/__init__.py': '', RULE: 'FIXED = False\n'}.items():
        (reader / name).parent.mkdir(parents=True, exist_ok=True)
        (reader / name).write_text(text, encoding='utf-8')
    git(reader, 'add', 'src')
    git(reader, 'commit', '-qm', 'fixture reader gap')
    owner = home / 'owner'
    git(home, 'clone', '--quiet', '--shared', '--no-checkout', '--', AUTOMATION.parents[1], owner)
    kept = ('re/automation/CaptureTools/Catalogue/Recipes', 're/automation/PairedCaptures/' + RECIPE)
    git(owner, 'sparse-checkout', 'set', '--cone', *kept, 're/automation/InferenceGrid/Authoring/Independent')
    git(owner, 'checkout', '--quiet', '--detach', git(AUTOMATION.parents[1], 'rev-parse', 'HEAD'))
    git(owner, 'rm', '-rq', '--cached', '--sparse', '.')
    qualification = owner / 're/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py'
    qualification.write_text(STAGE, encoding='utf-8')
    git(owner, 'add', '--sparse', *kept, qualification)
    git(owner, 'commit', '-qm', 'fixture owner stage')
    return reader, owner, registry, source, pin


class Case:
    def __init__(self, args, name, mode, budget=20, timeout=600, intake=None, decision='repair_tool'):
        self.home, self.mode = args.output / name, mode
        self.home.mkdir()
        reader, owner = self.home / 'reader', self.home / 'owner'
        base_reader, base_owner, base_registry, source, pin = args.template
        for origin, clone in ((base_reader, reader), (base_owner, owner)):
            revision = git(origin, 'rev-parse', 'HEAD')
            git(self.home, 'clone', '--quiet', '--shared', '--no-checkout', '--', origin, clone)
            git(clone, 'checkout', '--quiet', '--detach', revision)
        revision = git(reader, 'rev-parse', 'HEAD')
        self.registry, self.settings = self.home / 'registry', self.home / 'registry.json'
        shutil.copytree(base_registry, self.registry)
        receipt = self.registry / 'Captures' / RECIPE / 'structure.json'
        archives = [dict(a, path=str(self.registry / Path(a['path']).relative_to(base_registry))) for a in read(receipt)['archives']]
        Publish(receipt, dict(read(receipt), archives=archives))
        Publish(self.settings, dict(output=str(self.registry), reader=str(reader), reader_revision=revision))
        Publish(self.registry / 'Summary.json', dict(revision=git(owner, 'rev-parse', 'HEAD'), state='drained'))
        self.gap, self.job = progress(self.home / 'gap', revision, pin, source, intake=intake, decision=decision)
        self.pin = pin
        self.store, self.starts = self.gap.parent / 'store', self.home / 'starts.txt'
        self.target = self.store / 'gap-repairs' / self.job[:24]
        prices, reserved = self.home / 'prices.json', self.home / 'reserved.json'
        rate = dict(input=1, cached=0.5, output=10)
        Publish(prices, dict(currency='TEST', models={'gpt-6.1-terra': rate, 'gpt-6.1-sol': rate}))
        Publish(reserved, ['parabola-focus-7'])
        self.config = self.home / 'repairs.json'
        self.policy = dict(gap_config=str(self.gap), registry_config=str(self.settings), repo=str(owner), worktrees=str(self.home / 'trees'),
                           dispatcher=[*PYTHON, str(args.dispatcher), '--prices', str(prices)], agent_command=[], reserved=str(reserved),
                           max_calls=budget, timeout_seconds=timeout)
        self.use(mode)

    def use(self, mode):
        self.policy['agent_command'] = [*PYTHON, str(SELF), '--provider', mode, str(self.starts)]
        Publish(self.config, self.policy)

    def argv(self):
        return [*PYTHON, str(HERE / 'GapModelRepair.py'), '--config', str(self.config)]

    def step(self):
        report = json.loads(run(self.argv()))
        return report, report['gaps'][0]

    def count(self):
        return len(self.starts.read_text().splitlines()) if self.starts.is_file() else 0

    def records(self):
        return [read(p) for p in sorted((self.target / 'Repairs' / 'Usage').glob('*.json'))]


def reader_wait(args):
    case = Case(args, 'reader_wait', 'success', decision='investigate_reader')
    gap = read(case.gap)
    given = basis(case.policy, gap, Path(gap['ranking']), case.registry)
    prior = {digest([case.job, given]): 'investigate_reader requires a finished report naming a reader cause'}
    Publish(case.store / 'GapRepairs.json', dict(refusals=prior))
    report, row = case.step()
    require(row['status'] == 'waiting' and not report['refusals'] and case.count() == 0
            and not (case.store / 'GapRepairClaims.json').exists()
            and not (case.store / 'GapRepairBudget.json').exists(), json.dumps(report))
    run(progress_argv(case.gap, 'wake'))
    require(basis(case.policy, gap, Path(gap['ranking']), case.registry) == given, 'fixture cache inputs changed')
    Publish(case.store / 'GapRepairs.json', dict(refusals=prior))
    report, row = case.step()
    require(row['status'] == 'repair_proposed_replay_needed' and case.count() == 1 and not report['refusals']
            and report['budget']['charged'] == 1, json.dumps(report))
    case.step()
    require(case.count() == 1, 'reader result dispatched twice')
    return 'unfinished reader skipped without a claim and dispatched once after completion'


def success(args):
    case = Case(args, 'success', 'success')
    report, row = case.step()
    record, = case.records()
    require(row['status'] == 'repair_proposed_replay_needed', json.dumps(report))
    require(record['outcome'] == 'verified' and record['gap'] == case.job and record['level'] == 1 and record['retries'] == 0
            and record['elapsed_seconds'] >= 0, 'incomplete usage record')
    call, = record['calls']
    require(call['tokens'] == dict(input=2000, cached=1000, output=500, total=1500) and abs(call['cost'] - .0065) < 1e-9
            and (call['provider'], call['model'], call['effort'], call['level']) == ('fake', 'gpt-6.1-terra', 'medium', 1), 'wrong usage')
    text = json.dumps(record) + (case.store / 'GapRepairs.json').read_text(encoding='utf-8')
    require('SUMMARY' not in text and 'Repair the shared' not in text, 'a prompt or answer reached a record')
    status = json.loads(run(progress_argv(case.gap, 'status')))
    require(status['next_action'] is None or status['next_action'].get('repair', {}).get('status') != 'accepted', 'result approved itself')
    gap = next(r for r in [*status['blocked'], status['next_action']] if r and r['id'] == case.job)
    require(gap['repair']['status'] == 'repair_proposed_replay_needed' and gap['state'] != 'completed'
            and status['accepted_capabilities'] == 0, 'the result did not return to its gap, or closed it')
    for _ in range(2):
        report, row = case.step()
        require(report['status'] == 'waiting' and case.count() == 1, 'a repeated wake started another model')
    policy = read(case.gap)
    policy['workers'] = {'repair_tool': [*PYTHON, str(SELF), '--unused']}
    Publish(case.gap, policy)
    run(progress_argv(case.gap, 'status'))
    report, row = case.step()
    require(row['job'] != case.job and row['status'] == 'held' and 'already has a ticket' in row['reason'] and case.count() == 1
            and len(list(case.target.parent.iterdir())) == 1, 'a changed worker gave the same evidence a second ticket')
    return 'verified proposal returned to its open gap with tokens and cost; repeated wakes and a changed worker start nothing'


def rejected(args):
    case = Case(args, 'rejected', 'reject')
    rows = [case.step()[1] for _ in range(3)]
    require([r['status'] for r in rows] == ['repair_failed', 'repair_exhausted', 'repair_exhausted'], json.dumps(rows))
    records = case.records()
    require([(r['outcome'], r['level'], r['attempt'], r['retries']) for r in records] == [('rejected', 1, 1, 0), ('rejected', 2, 2, 1)]
            and case.count() == 2, 'wrong rejected records')
    status = case.store / 'GapProgress.json'
    summary = [*PYTHON, str(args.dispatcher.with_name('RepairUsage.py')), '--repairs', str(case.target / 'Repairs'),
               '--gap-report', str(status if status.is_file() else status_report(case))]
    text = run(summary)
    require('2 recorded runs, 0 runs without a record' in text, text)
    max((case.target / 'Repairs/Usage').glob('*.json')).unlink()
    text = run(summary)
    require('1 recorded runs, 1 runs without a record' in text, text)
    return 'rejected proposals escalate once, stop at the attempt limit and are never double counted; a lost record is recovered from its log'


def status_report(case):
    path = case.home / 'status.json'
    atomic(path, json.loads(run(progress_argv(case.gap, 'status'))))
    return path


def unavailable(args):
    case = Case(args, 'unavailable', 'unavailable')
    report, _ = case.step()
    require(report['status'] == 'waiting' and 'provider is unavailable' in report['wait'], json.dumps(report))
    require(case.records()[0]['outcome'] == 'provider_unavailable' and read(case.target / 'Repairs/DispatchState.json').popitem()[1] == 0,
            'a refused call used up an attempt')
    case.step()
    require(case.count() == 1, 'the provider hold was ignored')
    require(read(case.registry / 'Repairs/GapRuns.json') == {RECIPE: 0}, 'a refused call used up a recipe run')
    os.replace(case.target / 'Repairs/ProviderRetry.json', case.home / 'released.json')
    pause = case.registry / 'PauseRepairs.json'
    pause.write_text('{}')
    require('operator paused' in case.step()[0]['wait'] and case.count() == 1, 'the operator pause was ignored')
    pause.unlink()
    Publish(case.registry / 'Repairs/ProviderRetry.json', dict(after=time.time() + 600))
    require('provider is unavailable' in case.step()[0]['wait'] and case.count() == 1, 'the registry provider hold was ignored')
    (case.registry / 'Repairs/ProviderRetry.json').unlink()
    marker = case.gap.parent / 'stop.json'
    marker.touch()
    require('stop marker' in case.step()[0]['wait'] and case.count() == 1, 'the stop marker was ignored')
    marker.unlink()
    case.use('reject')
    require(case.step()[1]['status'] == 'repair_failed', 'the held repair did not resume')
    require([(r['attempt'], r['retries'], r['outcome']) for r in case.records()] == [(1, 0, 'provider_unavailable'), (1, 1, 'rejected')],
            'the repeated attempt has a wrong record')
    return 'a refused call keeps its attempt; provider hold, operator pause and stop marker start nothing'


def timeout(args):
    case = Case(args, 'timeout', 'timeout', timeout=5)
    _, row = case.step()
    record, = case.records()
    require(row['status'] == 'repair_failed' and record['outcome'] == 'timeout' and record['elapsed_seconds'] >= 5
            and record['calls'][0]['tokens']['total'] == 'unknown' and record['calls'][0]['cost'] == 'unknown', json.dumps(record))
    return 'a timed out call is recorded with unknown tokens and cost'


def interrupted(args):
    case = Case(args, 'killed', 'hang')
    with (case.home / 'killed.log').open('wb') as log:
        process, _ = start_process(case.argv(), str(HERE), dict(os.environ), log, log)
        started = process_start(process.pid, live=True)
        process.resume()
        until = time.monotonic() + 300
        while not case.count() and process.poll() is None and time.monotonic() < until:
            time.sleep(.2)
        require(case.count() == 1, 'the fake model did not start')
        require(stop_orphan(process.pid, started, 5, process.job_name), 'the pass could not be killed')
        process.close()
    require(case.records()[0]['outcome'] == 'unfinished' and read(case.store / 'GapRepairBudget.json')[0]['calls'] is None,
            'a killed run is not recorded as unfinished')
    case.use('reject')
    report, row = case.step()
    require(row['status'] == 'repair_exhausted' and case.count() == 2 and report['budget']['charged'] == 3, json.dumps(report))
    records = case.records()
    require([r['outcome'] for r in records] == ['unfinished', 'rejected'] and records[0]['calls'][0]['model'] == 'gpt-6.1-terra'
            and len(list(case.target.parent.iterdir())) == 1, 'the restart lost or repeated a record')
    return 'a killed run stays unfinished, keeps its charge, uses its attempt and is not counted twice'


def stopped(args):
    case = Case(args, 'stopped', 'hang')
    marker = case.gap.parent / 'stop.json'
    with ThreadPoolExecutor(1) as pool:
        step = pool.submit(case.step)
        until(lambda: case.count() == 1, 'the fake model did not start')
        model = int(case.starts.read_text().split()[1])
        require(process_start(model, live=True), 'the fake model is not running')
        marker.touch()
        report, _ = step.result(timeout=120)
    require(process_start(model, live=True) is None, 'the model outlived the stop marker')
    require('stop marker' in report['wait'] and case.records()[0]['outcome'] == 'unfinished' and report['budget']['charged'] == 2, json.dumps(report))
    return 'a stop marker ends the dispatcher and the model below it before the pass reports'


def failed_proof(args):
    case = Case(args, 'failed_proof', 'hang')
    names = Path(case.policy['reserved'])
    with ThreadPoolExecutor(1) as pool:
        step = pool.submit(case.step)
        until(lambda: case.count() == 1, 'the fake model did not start')
        model = int(case.starts.read_text().split()[1])
        Publish(names, [None])
        try:
            report, row = step.result(timeout=25)
        finally:
            Publish(names, [RECIPE])
    require(process_start(model, live=True) is None and row['status'] == 'held' and 'invalid reserved list' in row['reason'], json.dumps(report))
    require(case.step()[1]['status'] == 'not_eligible' and case.count() == 1, 'the held repair restarted on a reserved part')
    return 'a failed export stops the running model without a grace period and a later reservation prevents redispatch'


def withdrawn(args):
    case = Case(args, 'withdrawn', 'hang')
    names = Path(case.policy['reserved'])
    with ThreadPoolExecutor(1) as pool:
        step = pool.submit(case.step)
        until(lambda: case.count() == 1, 'the fake model did not start')
        model = int(case.starts.read_text().split()[1])
        Publish(names, ['parabola-focus-7', 'another-recipe'])
        time.sleep(15)
        require(process_start(model, live=True), 'an unrelated reservation ended the repair')
        Publish(names, ['parabola-focus-7', RECIPE])
        report, row = step.result(timeout=120)
    require(process_start(model, live=True) is None and row['status'] == 'held' and 'reserved source' in row['reason'], json.dumps(report))
    require(case.step()[1]['status'] == 'not_eligible' and case.count() == 1, 'a reserved ticket was sent again')
    return 'a source reserved during a repair ends the model, and its ticket is not sent again'


def shared(args):
    case = Case(args, 'shared', 'reject')
    repairs = case.registry / 'Repairs'
    Publish(repairs / 'RecipeRuns.json', {RECIPE: dict(stage=2, runs=15)})
    case.step()
    require(case.count() == 1 and read(repairs / 'GapRuns.json') == {RECIPE: 1}, 'a gap repair was not counted in the registry')
    require('limit of 16' in case.step()[1]['reason'] and case.count() == 1, 'gap repairs passed the shared limit')
    Publish(repairs / 'Classes.json', dict(tickets={RECIPE: 'fixture'}))
    ticket = dict(id='fixture', stage='read')
    Publish(repairs / RECIPE / 'Ticket.json', ticket)
    probe = ('import sys,json;from pathlib import Path;import RepairDispatch as D;p=Path(sys.argv[1]);r=D.RecipeRuns(p);'
             'print(json.dumps([sorted(D.HeldRecipes(p,r,16)),r,D.STAGES]))')

    def run():
        environment = dict(os.environ, PYTHONPATH=str(args.dispatcher.parent))
        result = subprocess.run([sys.executable, '-B', '-c', probe, str(repairs)], env=environment, capture_output=True, text=True, timeout=60)
        require(result.returncode == 0, result.stderr)
        return json.loads(result.stdout)

    def held(runs):
        Publish(repairs / 'RecipeRuns.json', {RECIPE: runs})
        return run()
    stage = held(dict(stage=99, runs=0))[2].index('read')
    require(held(dict(stage=stage, runs=15))[0] == [RECIPE] and not held(dict(stage=stage, runs=14))[0], 'the registry dispatcher ignores gap repairs')
    Publish(repairs / 'RecipeRuns.json', {})
    Publish(repairs / 'GapRuns.json', {RECIPE: 16})
    names, _, _ = run()
    require(not names, 'a released recipe was held again for old gap runs')
    Publish(repairs / 'RecipeRuns.json', {})
    require(charge_recipe(case.registry, RECIPE, 1) and read(repairs / 'RecipeRuns.json')[RECIPE]['gap_runs'] == 16, 'a gap repair did not start a released recipe from zero')
    Publish(repairs / 'GapRuns.json', {RECIPE: 1})
    names, runs, _ = held(dict(stage=stage - 1, runs=16))
    require(not names and runs[RECIPE] == dict(stage=stage, runs=0, gap_runs=1), 'a later stage did not renew the shared limit')
    return 'gap repairs and registry repairs share one limit of 16, and a later stage renews it for both'


def silent(args):
    case = Case(args, 'silent', 'silent', budget=2)
    report, row = case.step()
    record, = case.records()
    require(row['status'] == 'repair_failed' and record['outcome'] == 'rejected' and record['calls'] == 'unknown'
            and report['budget']['charged'] == 2, json.dumps(report))
    return 'missing usage data is recorded as unknown and charged at its maximum'


def budget(args):
    case = Case(args, 'budget', 'reject', budget=2)
    case.step()
    report, _ = case.step()
    require(report['status'] == 'waiting' and 'budget of 2 model calls' in report['wait'] and case.count() == 1, json.dumps(report))
    return 'a used up budget starts nothing'


def blocked(args):
    case = Case(args, 'blocked', 'success')
    Publish(Path(case.policy['reserved']), [RECIPE])
    require(case.step()[1]['status'] == 'not_eligible' and not case.target.exists(), 'a reserved recipe entered a ticket')
    Publish(Path(case.policy['reserved']), ['parabola-focus-7'])
    runs = case.registry / 'Repairs/RecipeRuns.json'
    Publish(runs, {RECIPE: dict(stage=2, runs=16)})
    require('limit of 16' in case.step()[1]['reason'] and case.count() == 0, 'the recipe limit was ignored')
    Publish(runs, {RECIPE: dict(stage=2, runs=15)})
    usage = case.target / 'Repairs/Usage'
    binding = json.loads(run(link_argv(case.settings, case.policy['repo'], case.gap, case.job, 'export')))
    usage.write_text('blocks every usage record')
    dispatch(settings(case.config), binding, 1,
             case.gap.parent / 'stop.json', case.home / 'dispatch.log', lambda: None)
    verified, = (case.target / 'Repairs/Attempts').glob('*/Verified.json')
    require(read(verified)['reader_changed'] and case.count() == 1, 'a failed usage record lost the repair')
    usage.unlink()
    require(case.step()[1]['status'] == 'repair_proposed_replay_needed' and case.count() == 1, 'a failed usage record repeated the repair')
    return 'reserved recipes and the recipe limit are refused; a failed usage record neither loses nor repeats a repair'


def missing_tools(args):
    case = Case(args, 'missing_tools', 'success', intake='ordinary.SLDPRT')
    receipt = case.registry / 'Captures' / RECIPE / 'structure.json'
    original = read(receipt)
    legacy = dict(original)
    del legacy['capture_tools']
    for name in ('A01', 'Z99'):
        Publish(case.registry / 'Plans' / (name + '.json'),
                dict(recipe=name, kind='structure', cases=dict(structure=dict(recipe=name))))
        Publish(case.registry / 'Captures' / name / 'structure.json', legacy)
    Publish(receipt, legacy)
    report, row = case.step()
    require(row['status'] == 'not_eligible' and 'without recorded capture tools' in row['reason'] and case.count() == 0, json.dumps(report))
    Publish(receipt, original)
    report, row = case.step()
    require(row['status'] == 'repair_proposed_replay_needed' and case.count() == 1 and not report['refusals'], json.dumps(report))
    return 'legacy matches on both sides of the unique complete recipe do not block dispatch, but alone remain ineligible'


def manifest_release(args):
    case = Case(args, 'manifest_release', 'success', intake='ordinary.SLDPRT')
    # Change only a private corpus manifest, leaving the real holdout roster untouched.
    clone = case.home / 'link'
    git(case.home, 'clone', '--quiet', '--shared', '--no-checkout', '--', AUTOMATION.parents[1], clone)
    local = clone / 're/automation'
    for pattern in ('*.py', 'FailureRecovery/Schema.sql', 'CaptureTools/Catalogue/Recipes/*.json'):
        for source in AUTOMATION.rglob(pattern):
            target = local / source.relative_to(AUTOMATION)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    manifest = local / 'Corpus.json'
    roster = read(AUTOMATION / 'Corpus.json')
    held = dict(path='fixture.SLDPRT', sha256=case.pin, split='holdout')
    Publish(manifest, dict(roster, assets=[*roster['assets'], held]))
    argv = case.argv()
    argv[argv.index(str(HERE / 'GapModelRepair.py'))] = str(local / HERE.relative_to(AUTOMATION) / 'GapModelRepair.py')
    for _ in range(2):
        report = json.loads(run(argv))
        require(len(report['refusals']) == 1 and 'reserved source' in report['gaps'][0]['reason'] and case.count() == 0, json.dumps(report))
    Publish(manifest, roster)
    report = json.loads(run(argv))
    require(report['gaps'][0]['status'] == 'repair_proposed_replay_needed' and case.count() == 1 and not report['refusals'], json.dumps(report))
    return 'a manifest-only release expires the cached refusal and dispatches once'


def intake(args):
    case = Case(args, 'intake', 'success', intake='canary.SLDPRT')
    for _ in range(2):
        report, row = case.step()
        require(row['status'] == 'not_eligible' and 'reserved source' in row['reason'] and len(report['refusals']) == 1 and case.count() == 0, json.dumps(report))
    listing(case.gap.parent, {'Operator/private-part.SLDPRT': case.pin})
    ranked, shared = (case.gap.parent / 'intake' / place / 'Parts' / (case.pin + '.SLDPRT') for place in ('Reads-fixture', '.'))
    receipt = case.registry / 'Captures' / RECIPE / 'structure.json'
    # Each fault is repaired without a change to the ranking or a listing, so the next reason shows that the link was asked again.
    for path, damage, refusal, kept in ((shared, b' ', 'differ from the intake hash', 0), (ranked, b' ', 'source hash changed', 0),
                                        (shared, None, 'cannot find|No such file', 0), (receipt, None, 'exactly one recorded recipe', 1)):
        raw = path.read_bytes()
        path.write_bytes(raw + damage) if damage else path.unlink()
        for _ in range(1 + kept):
            report, row = case.step()
            require(row['status'] == 'not_eligible' and re.search(refusal, row['reason']) and len(report['refusals']) == kept and case.count() == 0,
                    f'{refusal}: {json.dumps(report)}')
        path.write_bytes(raw)
    report, row = case.step()
    require(row['status'] == 'repair_proposed_replay_needed' and case.count() == 1 and not report['refusals'], json.dumps(report))
    return 'a pinned intake source reaches the dispatcher once a reserved name, damaged or missing copies and a missing receipt are repaired'


@contextmanager
def supervisor(case, repairs):
    guard, output = case.gap.parent, case.home / 'output'
    output.mkdir(exist_ok=True)
    status = guard / 'Status.json'
    Publish(status, dict(status='settled', pending_capture_batches=0, reason='no eligible progress-qualified successor cohort'))
    Publish(case.gap, dict(read(case.gap), stop_marker=str(guard / 'Stop.json')))
    config = guard / 'SupervisorConfig.json'
    pinned = lambda path: dict(config=str(path), sha256=hash_file(path))
    Publish(config, dict(revision=git(AUTOMATION.parents[1], 'rev-parse', 'HEAD'), output=str(output), workers={}, snapshot=hash_file(status),
                         gap_progress=pinned(case.gap), **({'gap_repairs': pinned(case.config)} if repairs else {})))
    with (case.home / 'supervisor.log').open('wb') as log:
        process = subprocess.Popen([*PYTHON, str(HERE / 'CheckGapSupervision.py'), '--serve', str(HERE.parent / 'SuperviseResearch.py'),
                                    str(config)], stdout=log, stderr=log)
        try:
            yield lambda: Read(output / 'Supervisor.json', {}).get('workers', {})
        finally:
            (guard / 'Stop.json').touch()
            process.wait(timeout=60)
            (guard / 'Stop.json').unlink()
    require(process.returncode == 0, 'supervisor failed; inspect supervisor.log')


def until(test, reason, seconds=400):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if test():
                return
        except (OSError, ValueError, KeyError):
            pass
        time.sleep(.2)
    raise ValueError(reason)


def supervised(args):
    case = Case(args, 'supervised', 'reject')
    with supervisor(case, False) as workers:
        until(lambda: 'wait' in workers()['gap_progress'], 'gap queue did not settle')
        require('gap_repairs' not in workers(), 'repairs ran without configuration')
    require(case.count() == 0 and not (case.store / 'GapRepairs.json').exists(), 'the disabled link was active')
    calls = case.policy.pop('max_calls')
    case.use('reject')
    with supervisor(case, True) as workers:
        until(lambda: workers()['gap_repairs']['state'] == 'held', 'a configuration without a budget was accepted')
    require(case.count() == 0, 'a model started without a budget')
    case.policy['max_calls'] = calls
    case.use('reject')
    with supervisor(case, True) as workers:
        until(lambda: workers()['gap_repairs']['state'] == 'waiting' and case.count() == 2, 'the supervisor did not finish the repair')
    report = read(case.store / 'GapRepairs.json')
    require(report['gaps'][0]['status'] == 'repair_exhausted' and len(case.records()) == 2, json.dumps(report))
    return 'off without configuration or budget; when on, the supervisor runs both attempts and stops'


CASES = dict(reader_wait=reader_wait, success=success, supervised=supervised, unavailable=unavailable, rejected=rejected, killed=interrupted, blocked=blocked,
             timeout=timeout, silent=silent, budget=budget, intake=intake, missing_tools=missing_tools, manifest_release=manifest_release, stopped=stopped, withdrawn=withdrawn, failed_proof=failed_proof, shared=shared)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reader-root', type=Path, required=True)
    parser.add_argument('--dispatcher', type=Path, required=True, help='RepairDispatch.py of a checkout that records usage')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--only', nargs='+', choices=CASES, default=list(CASES))
    parser.add_argument('--parallel', type=int, default=2)
    args = parser.parse_args()
    args.output, args.dispatcher = args.output.resolve(), args.dispatcher.resolve(strict=True)
    args.reader_root = args.reader_root.resolve(strict=True)
    args.output.mkdir(parents=True)
    args.template = template(args.output / 'template', args.reader_root)
    failed = 0

    def guarded(name):
        begun = time.monotonic()
        try:
            return True, CASES[name](args), time.monotonic() - begun
        except Exception as error:
            return False, f'{type(error).__name__}: {error}', time.monotonic() - begun

    with ThreadPoolExecutor(args.parallel) as pool:
        for name, (ok, text, seconds) in zip(args.only, pool.map(guarded, args.only)):
            failed += not ok
            print(f"{'passed' if ok else 'FAILED'}: {name} ({seconds:.0f} s): {text}", flush=True)
    return bool(failed)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--provider']:
        sys.exit(provider(sys.argv[2], Path(sys.argv[3])))
    sys.exit(main())
