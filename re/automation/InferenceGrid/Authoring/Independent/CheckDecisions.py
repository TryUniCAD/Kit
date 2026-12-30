# SPDX-License-Identifier: MIT
"""Run the decision worker through the real queue, kill it, refuse reserved parts before opening them and repeat its reports."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import signal
import subprocess
import sys
import time
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]
from CheckGapProgress import write
from CheckGapSupervision import read, require, wait_for
from CheckReaderStops import ledger
from ReaderStopWorker import exposed
from ExposureStore import ExposureStore
from GapProgress import inputs
import DecisionWorker
import GapIntake
from DecisionWorker import API, BASELINES, DECISIONS, UNIT, Captures, Changed, controls, decide, documented, primitive, saves, separate, target_name, program_of
from Records import digest

WORKER = HERE / 'DecisionWorker.py'
REPORTS = ('Decision.json', 'Decision.md')
QUEUED = tuple(kind for kind in DECISIONS if kind != 'read_folder_record')
FOLDERS = ('Annotations', 'Comments', 'Exploded Views', 'Lights and Cameras')
SCENES = ROOT / 're/solidworks/v2026/corpus/light-counts'


def fixture(root, ranking, selection, intake):
    """Queue one gap to kill, one whose parts are all reserved, one of each decision, one no recipe can author, and one with a reserved part."""
    pairs = [(d, g) for d, g in zip(selection['decisions'], ranking['ranked']) if d['decision'] in QUEUED and g['usable_sources']]
    by_kind = {kind: min((p for p in pairs if p[0]['decision'] == kind), key=lambda p: (len(p[1]['usable_sources']), p[1]['gap']), default=None)
               for kind in QUEUED}
    require(all(by_kind.values()), 'the ranking lacks a usable gap for: ' + ', '.join(k for k, v in by_kind.items() if v is None))
    pins = {pin for d, g in by_kind.values() for pin in g['sources']}
    spare = next((p for p in pairs if not pins & set(p[1]['sources'])), None)
    require(spare is not None, 'the ranking lacks a gap with parts of its own to reserve')
    killed = copy.deepcopy(by_kind['missing_primitive'])
    unknown = copy.deepcopy(by_kind['missing_primitive'])
    for index, pair in enumerate((killed, unknown)):
        for item in pair:
            item['gap'] = sha256(f'decision-check-{index}'.encode()).hexdigest()[:16]
    for item in unknown:
        item['owner'] = dict(item['owner'], native_type='Rib', native_class=None)
    pins |= set(spare[1]['sources'])
    several = next((p for p in pairs if len(p[1]['usable_sources']) > 1 and set(p[1]['usable_sources']) - pins), None)
    require(several is not None, 'the ranking lacks a gap with several parts and one of its own to reserve')
    partial = copy.deepcopy(several)
    for item in partial:
        item['gap'] = sha256(b'decision-check-partial').hexdigest()[:16]
    chosen = [killed, spare, *by_kind.values(), unknown, partial]
    parts = {pin: dict(part, paths=[str(intake / 'Parts' / (pin + '.SLDPRT'))]) for pin, part in ranking['parts'].items()}
    write(root / 'Ranking.json', dict(ranking, ranked=[g for _, g in chosen], parts=parts))
    write(root / 'Selection.json', dict(selection, decisions=[d for d, _ in chosen], batches={},
                                        ranking_sha256=sha256((root / 'Ranking.json').read_bytes()).hexdigest()))
    return chosen, min(set(partial[1]['usable_sources']) - pins)


def guarded_worker(mode, *options):
    blocked = set() if mode == 'interrupt' else set(read(Path(mode)))
    def guard(event, args):
        if event != 'open' or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        path = Path(os.fsdecode(args[0]))
        if str(path) in blocked:
            raise AssertionError('check intercepted a forbidden part open: ' + str(path))
        if mode == 'interrupt' and path.name == 'Decision.md':
            os._exit(97)
    sys.addaudithook(guard)
    sys.argv = [str(WORKER), *options]
    runpy.run_path(str(WORKER), run_name='__main__')


def command(args, output, guard=None, captures=True, exposure=None):
    flags = [sys.executable, '-X', 'utf8', '-B']
    argv = [*flags, str(Path(__file__).resolve()), '--guard-worker', str(guard)] if guard else [*flags, str(WORKER)]
    argv += ['--reader-root', str(args.reader_root), '--reader-revision', args.reader_revision, '--output', str(output), '--intake', str(args.intake)]
    argv += [v for path in args.captures if captures for v in ('--captures', str(path))]
    return argv + (['--exposure-store', str(exposure)] if exposure else [])


def roster_gate(args, root):
    """Learn the reserved sizes with the intake, then judge each altered roster file itself and not its intake copy."""
    gate = Captures(root / 'Exposure.sqlite3', args.intake, args.captures)
    gate.reserved_sizes()
    gate.intake = None
    return gate


def refusals(args, root):
    """Offer the roster gate rows it must refuse, with every part open intercepted."""
    good = next(row for path in args.captures for row in read(path)['roster'] if row['scope'] == 'parent_audit' and 'revolve' not in row['file']
                and row['sha256'] not in {Path(name).stem for name in read(root / 'Reserved.json')})
    gate = roster_gate(args, root)
    held = next(iter(gate.reserved['hashes']))
    exposed = read(root / 'Reserved.json')[0]
    changed = root / 'changed' / Path(good['file']).name
    changed.parent.mkdir()
    beside = changed.with_name('measurements.json')
    beside.write_bytes(Path(good['file']).with_name('measurements.json').read_bytes())
    # The gate must refuse another part under a false roster hash without reading it.
    changed.write_bytes(b'another part')
    changed.with_name('neutral.SLDPRT').write_bytes(b'another part')
    def forge(name, size):
        forged = root / name / Path(good['file']).name
        forged.parent.mkdir()
        with forged.open('wb') as stream:
            stream.truncate(size)
        claimed = json.loads(beside.read_bytes())
        for save in claimed['saves']:
            save['size_bytes'] = size
        claimed = json.dumps(claimed).encode()
        forged.with_name('measurements.json').write_bytes(claimed)
        return dict(good, file=str(forged), measurement=sha256(claimed).hexdigest())
    unsized = ExposureStore(str(root / 'Unsized.sqlite3'))
    unsized.Reserve('decision-check', ['archive:' + 'f' * 64], 'validation:decision-check')
    unsized.close()
    blind = Captures(root / 'Unsized.sqlite3', None, args.captures)
    trials = (('path names a reserved set', dict(good, recipe='revolve-thin')),
              ('size of a reserved part', forge('forged', max(gate.reserved_sizes()))),
              ('size of a reserved part', forge('exposed', Path(exposed).stat().st_size)),
              ('its size differs', dict(good, file=str(changed))),
              ('do not show that', dict(good, file=str(changed.with_name('neutral.SLDPRT')))),
              ('path names a reserved set', dict(good, file=str(Path(good['file']).with_name('holdout.SLDPRT')))),
              ('corpus marks it holdout or quarantine', dict(good, sha256=held)),
              ('exposure store reserves it', dict(good, sha256=Path(exposed).stem)),
              ('not a regular part file', dict(good, file=str(Path(good['file']).parent / '..' / Path(good['file']).parent.name / Path(good['file']).name))))
    trials = [(gate, *trial) for trial in trials] + [(blind, 'whose size is unknown', good)]
    armed = [True]
    def guard(event, arguments):
        if armed and event == 'open' and str(arguments[0]).lower().endswith('.sldprt'):
            raise AssertionError('a refused roster part was opened: ' + str(arguments[0]))
    sys.addaudithook(guard)
    try:
        for judge, why, row in trials:
            try:
                judge.capture(row)
            except ValueError as error:
                require(why in str(error), f'expected "{why}", got "{error}"')
            else:
                raise ValueError('the roster gate admitted a row it must refuse: ' + why)
    finally:
        armed.clear()
    changed.write_bytes(bytes(Path(good['file']).stat().st_size))
    for why, row in (('differ from the roster hash', dict(good, file=str(changed))),
                     ('do not show that', dict(good, sha256='0' * 64)), ('do not show that', dict(good, recipe='plane-angle'))):
        try:
            gate.capture(row)
        except ValueError as error:
            require(why in str(error), str(error))
        else:
            raise ValueError('the roster gate admitted a save it must refuse: ' + why)
    return len(trials) + 3


def changed_saves(args, root):
    """Replace, remove and restore a save and its measurements after the gate fixed their state. Only the first state may be read."""
    gate = roster_gate(args, root)
    good = next(row for rows in gate.rows.values() for row in rows if gate.measurement(row) and 'revolve' not in row['file'])
    folder = root / 'moved'
    folder.mkdir()
    save, beside = folder / Path(good['file']).name, folder / 'measurements.json'
    raw = {save: Path(good['file']).read_bytes(), beside: Path(good['file']).with_name('measurements.json').read_bytes()}
    for path, content in raw.items():
        path.write_bytes(content)
    row = dict(good, file=str(save))
    gate.rows = {good['recipe']: [row]}
    gate.freeze()
    def ends(call, why):
        try:
            call(good['recipe'])
        except Changed:
            return
        raise ValueError('a save that changed during the run was used or passed over: ' + why)
    require(gate.capture(row) == raw[save] and gate.measured(good['recipe'])[0], 'an unchanged save was refused')
    for path, content in raw.items():
        for altered in (content[::-1], None):
            path.unlink() if altered is None else path.write_bytes(altered)
            gate.kept.clear()
            ends(gate.retained, path.name)
            ends(lambda _: gate.author(row['sha256']), path.name)
            if path == beside:
                ends(gate.measured, path.name)
            path.write_bytes(content)
            require(gate.capture(row) == raw[save], 'a restored save was refused')
    save.unlink()
    gate.frozen = None
    gate.freeze()
    save.write_bytes(raw[save])
    ends(gate.retained, 'appeared')
    return len(raw) * 2 + 1


def returned_saves(args, root, item, direct, queued):
    """Hand one job a returned roster next to the configured ones. The name must hold it once, with the state of its saves."""
    folder = root / 'given'
    folder.mkdir()
    gate = roster_gate(args, root)
    good = next(row for rows in gate.rows.values() for row in rows if gate.measurement(row) and 'revolve' not in row['file'])
    save, roster = folder / Path(good['file']).name, folder / 'Returned.json'
    raw = Path(good['file']).read_bytes()
    save.write_bytes(raw)
    save.with_name('measurements.json').write_bytes(Path(good['file']).with_name('measurements.json').read_bytes())
    write(roster, {'training_only': True, 'qualification': False, 'roster': [dict(good, file=str(save))]})
    def named():
        pin = digest([sha256(roster.read_bytes()).hexdigest(), GapIntake.retained(queued, roster)])
        return ('gap-' + digest(dict(item['identity'], returned=pin)), queued, item['identity']['worker']), pin
    configured, (name, pin) = GapIntake.retained(queued), named()
    save.write_bytes(raw[::-1])
    require(named() != (name, pin) and GapIntake.retained(queued) == configured, 'a returned save is not named, or is named with the configured saves')
    given = {'GAP_RETURNED': str(roster), 'GAP_RETURNED_PIN': pin}
    output = lambda label: command(args, folder / label, exposure=root / 'Exposure.sqlite3')
    changed = direct(2, 'given/changed.json', output('changed'), name, **given)
    save.write_bytes(raw)
    require(named() == (name, pin), 'a restored returned save kept another name')
    trials = {'changed': (changed, 'a returned save changed after this job was named'),
              'unnamed': (direct(2, 'given/unnamed.json', output('unnamed'), GAP_RETURNED=str(roster), GAP_RETURNED_PIN=''), 'job identity does not match'),
              'lost': (direct(2, 'given/lost.json', output('lost'), name, GAP_RETURNED='', GAP_RETURNED_PIN=pin), 'job identity does not match')}
    for label, (run, why) in trials.items():
        result = read(folder / (label + '.json'))
        require(run.returncode == 0 and result['outcome'] == 'waiting_evidence' and why in result['reason'] and not (folder / label).exists(),
                f'{label}: ' + result['reason'])
    run = direct(2, 'given/kept.json', output('kept'), name, **given)
    require(run.returncode == 0 and (folder / 'kept' / name[0][:24]).is_dir(), 'the job refused its returned saves: ' + run.stderr[-800:] + read(folder / 'kept.json')['reason'])
    report = read(folder / 'kept' / name[0][:24] / 'Decision.json')
    require(sorted(report['captures']) == sorted(sha256(path.read_bytes()).hexdigest() for path in (*args.captures, roster)), 'the report does not list each roster once')


def read_store(root):
    """Reading the exposure store beside the queue must keep a job's name. A new reservation must change it, even before it is merged."""
    path = root / 'Read.sqlite3'
    store = ExposureStore(str(path))
    store.Reserve('decision-check', ['archive:' + 'a' * 64], 'validation:decision-check')
    store.close()
    name = lambda: GapIntake.fingerprint([str(path)], folders=False)
    first, until = name(), time.monotonic() + 5
    def reading():
        while time.monotonic() < until:
            exposed(path)
    with ThreadPoolExecutor(3) as pool:
        readers = [pool.submit(reading) for _ in range(3)]
        names = {name() for _ in iter(lambda: time.monotonic() < until, False)}
        for reader in readers:
            reader.result()
    require(names == {first}, 'reading the exposure store renamed the jobs')
    store = ExposureStore(str(path))
    store.Reserve('decision-check-2', ['archive:' + 'b' * 64], 'validation:decision-check')
    require(name() != first, 'a new reservation was not seen while the store was open')
    store.close()
    require(name() != first, 'a new reservation was not seen')


def altered_controls(args, root):
    """Take a recipe with every control, then lose its edit, unit and baseline parts one at a time."""
    gate, api = roster_gate(args, root), documented()
    recipe = next((name for name in sorted(gate.rows) if controls(gate, name, api)['status'] == 'complete'), None)
    require(recipe is not None, 'no recipe in the roster has every control')
    rows = gate.rows[recipe]
    first = next(row for row in rows if gate.save(row) == BASELINES[0])
    (root / 'same').mkdir()
    (root / 'same/measurements.json').write_bytes(Path(first['file']).with_name('measurements.json').read_bytes())
    def twin(row):
        copied = root / 'same' / Path(row['file']).name
        copied.write_bytes(gate.capture(first))
        return dict(first, file=str(copied))
    trials = (('one driving edit', lambda name: name.startswith('edit-'), lambda row: dict(row, sha256='0' * 64)),
              ('unit change', lambda name: name == UNIT, lambda row: dict(row, file=str(root / 'absent' / Path(row['file']).name))),
              ('two baseline saves', lambda name: name == BASELINES[0], lambda row: dict(row, file=str(root / 'holdout' / Path(row['file']).name))),
              ('two baseline saves', lambda name: name in BASELINES, twin))
    for lost, match, change in trials:
        gate.kept.clear()
        gate.rows[recipe] = [change(row) if match(gate.save(row)) else row for row in rows]
        found = controls(gate, recipe, api)
        require(found['status'] != 'complete' and found['missing'] == [lost] and found['refused_saves'],
                f'a lost control was counted as retained: {lost}: ' + json.dumps(found)[:600])
    require(any('same bytes' in row['reason'] for row in found['refused_saves']), 'one part under two names was not refused for its bytes')
    gate.kept.clear()
    seeded = controls(gate, 'mirror-body', api)
    require(seeded['edits_of_other_features'] and seeded['missing'] == ['one driving edit']
            and not any('seed_width' in save['save'] for save in seeded['request']['saves']),
            'an edit of the seed sketch counted as an edit of the mirror: ' + json.dumps(seeded)[:600])
    owned = SimpleNamespace(save=gate.save, measurement=lambda row: {'configured_case': {'options': {'program': {
        'operation': {}, 'bindings': {'size': {'owner': row['owner']}}}}}})
    edits = [{'recipe': 'one', 'file': 'one-solidworks-edit-size-2.SLDPRT', 'owner': owner} for owner in ('RecipeFeature', 'SeedFeature')]
    require([DecisionWorker.driven(owned, row, None) for row in edits] == [True, False], 'one save took its edit owner from another save of that name')
    return recipe, len(trials)


def partial_evidence(args, root):
    """Hide the reader field of one record, then add one unlisted record to a matched gap. Neither may still be decided."""
    import RecordClasses
    gate, api = roster_gate(args, root), documented()
    planes = ('plane-angle', 'plane-offset', 'plane-parallel')
    records = {recipe: [found for _, found in saves(gate, recipe, 2)[0]] for recipe in planes}
    listed = gate.rows[planes[0]]
    lost = dict(listed[0], file=str(root / 'absent' / Path(listed[0]['file']).name))
    gate.rows[planes[0]] = [lost, *listed]
    found, refused = saves(gate, planes[0], 8)
    require(listed[0]['sha256'] in {row['sha256'] for row, _ in found} and not refused, 'a refused copy hid a valid copy of the same save')
    gate.rows[planes[0]] = listed
    everything = {recipe: [found for _, found in saves(gate, recipe, len(gate.rows[recipe]))[0]] for recipe in planes}
    unread = everything[planes[0]][-1].part.data
    require(len(everything[planes[0]]) > 2 and unread not in [f.part.data for f in everything[planes[0]][:2]], 'no save lies beyond the limit')
    kept = DecisionWorker.separate, DecisionWorker.choose
    try:
        DecisionWorker.separate = lambda *_: {'kind': 'class_tag', 'proven': True}
        for rows, odd, expected in ((listed, None, True), (listed, unread, False), ([*listed, dict(lost, sha256='0' * 64)], None, False),
                                    (listed[:1], None, False)):
            gate.rows[planes[0]] = rows
            DecisionWorker.choose = lambda selector, item: {'recipes': [] if item.part.data == odd else [
                recipe for recipe, items in everything.items() if item.part.data in [f.part.data for f in items]]}
            selector = DecisionWorker.compare(gate, planes, 2)['selector']
            require(selector['proven'] is expected and expected is not bool(selector.get('against')), f'{len(rows)} listed save(s) gave the wrong proof')
    finally:
        DecisionWorker.separate, DecisionWorker.choose = kept
    gate.rows[planes[0]] = [dict(row, recipe=planes[0]) for row in gate.rows[planes[1]]]
    require(gate.measured(planes[0]) == (None, None), 'measurements of another recipe were used')
    gate.rows[planes[0]] = listed
    original, victim = RecordClasses.field_at, records[planes[-1]][0]
    try:
        RecordClasses.field_at = lambda found, offset: 'field'
        every = separate(records, {}, set())
        RecordClasses.field_at = lambda found, offset: None if found is victim else 'field'
        most = separate(records, {}, set())
    finally:
        RecordClasses.field_at = original
    require(every['kind'] == most['kind'] == 'class_tag' and every['proven'] and not most['proven'],
            'a class tag must be proven by a field in every record, and only then')
    original = RecordClasses.field_at, RecordClasses.class_at
    selector = {'kind': 'class_tag', 'offset_after_name': 0, 'reader_field': 'field', 'values': {'one': 'class', 'two': 'other'}}
    try:
        RecordClasses.class_at = lambda found, offset: 'class'
        for field, expected in (('field', ['one']), ('another field', []), (None, [])):
            RecordClasses.field_at = lambda found, offset: field
            require(DecisionWorker.choose(selector, victim)['recipes'] == expected, f'a live tag in {field} was matched to the proven field')
    finally:
        RecordClasses.field_at, RecordClasses.class_at = original
    (row, target), = saves(gate, 'cosmetic-thread-blind', 1)[0]
    held = []
    marked = {'ranking': {'parts': {'0' * 64: {'split': 'holdout', 'paths': []}}}, 'decision': {'usable_sources': ['0' * 64]}}
    require(not list(DecisionWorker.live_records(gate, marked['decision'], {}, marked['ranking'], held)) and len(held) == 1,
            'a usable source marked holdout was skipped without a refusal')
    support = next(f for f in target.part.model.features if f.name == 'SeedFeature')
    matched = (row['sha256'], None, support.object_id, RecordClasses.record(target.part, support.object_id))
    require(target.name == target_name(program_of(row['recipe'])), 'the target record changed')
    decision = {'owner': {'native_type': None, 'native_class': None}}
    require(primitive(gate, [matched], decision, args, api)[1] == 'resolved', 'a matched supporting record was not resolved')
    status, reason = primitive(gate, [matched, ('0' * 64, *matched[1:])], decision, args, api)[1:]
    require(status == 'unresolved' and '1 of 2' in reason, 'one supporting record resolved a gap with an unmatched record: ' + reason)
    whole = (row['sha256'], None, None, target)
    require(primitive(gate, [whole], decision, args, api)[1] == 'resolved', 'a matched target record was not resolved')
    status, reason = primitive(gate, [whole, ('0' * 64, *whole[1:])], decision, args, api)[1:]
    require(status == 'unresolved' and '1 of 2' in reason, 'a record with only the class of a matched target was resolved: ' + reason)
    status, reason = primitive(gate, [('0' * 64, *whole[1:])], decision, args, api)[1:]
    require(status == 'unresolved' and 'same recovered class' in reason, 'a record with no verified save was resolved by its class: ' + reason)
    listed = gate.rows[row['recipe']]
    for why, change in (('path names a reserved set', {row['recipe']: [dict(r, file=str(root / 'holdout.SLDPRT')) for r in listed]}),
                        ('do not show that plane-angle authored it', {row['recipe']: [], 'plane-angle': [dict(row, recipe='plane-angle')]})):
        before = dict(gate.rows)
        gate.rows.update(change)
        shown = primitive(gate, [matched], decision, args, api)[0]['records'][0]
        gate.rows = before
        require(shown['recipe'] is None and why in shown['refused_save'], f'a live record was attributed although its save {why}: ' + json.dumps(shown)[:400])
    gate.rows['plane-angle'], gate.capture = [*gate.rows['plane-angle'], dict(row, recipe='plane-angle')], lambda row: b''
    require(gate.author(row['sha256'])[0] is None and 'several recipes' in gate.author(row['sha256'])[1], 'bytes held by two recipes were given to one')
    del gate.capture
    gate.rows['plane-angle'].pop()
    live = [(str(index), None, 'record', index) for index in range(2)]
    compared = {'selector': {'kind': 'class_tag', 'proven': True, 'offset_after_name': 0, 'values': {}, 'reader_field': 'field'},
                'saves': {'one': [], 'two': []}, 'refused': []}
    kept = DecisionWorker.compare, DecisionWorker.choose
    try:
        DecisionWorker.compare = lambda *_: dict(compared)
        for names, expected in ((['one'], 'resolved'), ([], 'unresolved'), (['one', 'two'], 'unresolved')):
            DecisionWorker.choose = lambda selector, found: {'value': 'class', 'recipes': names if found else ['one']}
            outcome = decide(gate, live, {'recipes': ['one', 'two']}, argparse.Namespace(saves=8), api)
            require(outcome[1] == expected, f'a live record that matches {len(names)} candidates gave {outcome[1]}: ' + outcome[2])
    finally:
        DecisionWorker.compare, DecisionWorker.choose = kept


def folders(args, root):
    """Queue folder gaps with and without stored content. Only records that equal an unused folder may leave the owner's list."""
    ranking, selection = read(args.ranking), read(args.selection)
    chosen = [(dict(d, decision='read_folder_record', next='read every field'), g) for d, g in zip(selection['decisions'], ranking['ranked'])
              if g['category'] == 'housekeeping' and g['owner']['native_type'] in FOLDERS]
    require({g['owner']['native_type'] for _, g in chosen} == set(FOLDERS), 'the ranking lacks a folder gap')
    root.mkdir()
    (root / 'guard').mkdir()
    parts = {pin: dict(part, paths=[str(args.intake / 'Parts' / (pin + '.SLDPRT'))]) for pin, part in ranking['parts'].items()}
    write(root / 'Ranking.json', dict(ranking, ranked=[g for _, g in chosen], parts=parts))
    write(root / 'Selection.json', dict(selection, decisions=[d for d, _ in chosen], batches={},
                                        ranking_sha256=sha256((root / 'Ranking.json').read_bytes()).hexdigest()))
    write(root / 'Gap.json', {'selection': str(root / 'Selection.json'), 'ranking': str(root / 'Ranking.json'), 'store': str(root / 'store'),
                              'stop_marker': str(root / 'guard' / 'Stop.json'), 'timeout_seconds': 1200,
                              'workers': {'read_folder_record': command(args, root / 'reports')}})
    items = inputs(root / 'Gap.json')[2]
    for _ in items:
        run = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(HERE / 'GapProgress.py'), '--config', str(root / 'Gap.json'), 'wake'],
                             capture_output=True, encoding='utf-8', timeout=1200)
        require(run.returncode == 0, 'folder wake failed: ' + run.stderr[-1500:])
    jobs, aside = ledger(root / 'store')[0], []
    for item, (_, gap) in zip(items, chosen):
        state, _, reason = jobs[item['id']]
        report = read(root / 'reports' / item['id'][:24] / 'Decision.json')
        carrying = [row for row in report['finding']['records'] if row['value'] or not row['known']]
        require({row['sha256'] for row in report['finding']['records']} == set(gap['usable_sources']), 'a part was left out of a folder report')
        require((state == 'completed') == (report['gap_status'] == 'set_aside') == (not carrying), 'a folder outcome differs from its records: ' + reason)
        require('not decoded' in reason if not carrying else 'The gap stays open' in reason, 'a folder outcome claims too much: ' + reason)
        aside += [gap['owner']['native_type']] if not carrying else []
    status = read(root / 'store/GapProgress.json')
    require('waiting_owner' not in status['counts_by_state'] and status['accepted_capabilities'] == 0, 'a folder gap still waits for its owner')
    require(sorted(aside) == ['Annotations', 'Comments', 'Exploded Views'], 'the wrong folder gaps were set aside: ' + ', '.join(sorted(aside)))
    return aside, len(chosen)


def folder_contents(args):
    """Lights, history items, a new name, one changed field and one lost field must each count as stored content."""
    import FolderRecords
    lights = {}
    for name in ('OneLights', 'TwoLights'):
        path = SCENES / (name + '.SLDPRT')
        DecisionWorker.Gate(None).admit(None, path)
        part = FolderRecords.read(path.read_bytes())
        lights[name] = FolderRecords.record(part, 6).carried
        require(FolderRecords.record(part, 24).carried.get('f3c8.n') == 4, name + ' history items were not seen')
    require([lights[n]['f60.list.n'] for n in lights] == [2, 3], 'the saved light count was not seen')
    comments = FolderRecords.record(part, 8)
    node = part.found[8][0][1]
    require(comments.known and not comments.carried, 'an unused folder counts as content')
    fields, title = node.FieldsValue, node.FieldsValue['f18'].FieldsValue
    require(all(type(value) is dict for value in (fields, title)), 'the reader nodes cannot be altered')
    for target, key, value in ((title, 'f08', 'Site notes'), (fields, 'f370', 1), (fields, 'f344', 0)):
        kept = target[key]
        target[key] = value
        altered = FolderRecords.record(part, 8)
        require(altered.carried or not altered.known, f'a changed {key} was not seen')
        target[key] = kept
    require('extra' not in fields, 'the unused folder already has an extra field')
    for value, key in (({}, 'extra'), ({'child': {}}, 'extra.child'), ([{}], 'extra[0]')):
        fields['extra'] = value
        try:
            altered = FolderRecords.record(part, 8)
            require(altered.carried == {key: {}}, 'a new empty mapping was not retained')
            _, outcome, _ = DecisionWorker.folder(None, [('test', None, 8, altered)], {}, None, None)
            require(outcome == 'unresolved', 'an empty mapping was set aside')
        finally:
            del fields['extra']
    require(not FolderRecords.record(part, 8).carried, 'a removed extra field was retained')
    kept = fields.pop('f370')
    require(FolderRecords.record(part, 8).carried == {'f370': 'absent'}, 'a lost field was not seen')
    fields['f370'] = kept


def pinned_tools(root):
    """A change to any file a decision reads must give its jobs a new identity."""
    rows, original = [], GapIntake.digest
    try:
        GapIntake.digest = rows.extend
        GapIntake.dependencies([str(WORKER)])
    finally:
        GapIntake.digest = original
    names, tools = {name for name, _ in rows}, 're/automation/CaptureTools/Catalogue/'
    missing = {WORKER.relative_to(ROOT).as_posix(), (HERE / 'RecordClasses.py').relative_to(ROOT).as_posix(),
               (HERE / 'FolderRecords.py').relative_to(ROOT).as_posix(), API.relative_to(ROOT).as_posix(),
               're/automation/FeatureRecipeSpecs.json', tools + 'Recipes/RecipeRegistry.py', tools + 'Recipes/FeatureInsertRecipes.json',
               tools + 'SolidWorks/Programs/ProgramPhases.cs'} - names
    require(not missing, 'the job identity leaves out: ' + ', '.join(sorted(missing)))
    folder = root / 'pinned'
    folder.mkdir()
    save, beside, roster = folder / 'recipe-solidworks-baseline-a.SLDPRT', folder / 'measurements.json', folder / 'Manifest.json'
    part = b'first'
    note = json.dumps({'configured_case': {'recipe': 'recipe'}, 'saves': [{'file': save.name, 'sha256': sha256(part).hexdigest(), 'size_bytes': len(part)}]}).encode()
    row = {'file': str(save), 'sha256': sha256(part).hexdigest(), 'measurement': sha256(note).hexdigest(), 'recipe': 'recipe',
           'scope': 'parent_audit', 'role': 'baseline'}
    write(roster, {'training_only': True, 'qualification': False, 'roster': [row]})
    state = lambda worker=WORKER: GapIntake.dependencies([str(worker), '--captures', str(roster)])
    empty, other = state(), state(HERE / 'RetainedWorker.py')
    for item, raw in ((beside, note), (save, part)):
        lacking = state()
        item.write_bytes(raw)
        time, before = item.stat().st_mtime_ns, state()
        require(before != lacking, f'{item.name} appeared without new work')
        item.write_bytes(raw[::-1])
        os.utime(item, ns=(time, time))
        require(item.stat().st_mtime_ns == time and before != state(), f'{item.name} was replaced with the same size and time without new work')
        require(other == state(HERE / 'RetainedWorker.py'), 'a retained save repeated the work of another worker')
        item.write_bytes(raw)
        require(before == state(), f'an unchanged {item.name} repeated finished work')
    for item in (save, beside):
        before = state()
        item.unlink()
        require(before != state(), f'{item.name} went away without new work')
    require(state() == empty, 'the same missing files gave different work')
    opened = []
    sys.addaudithook(lambda event, arguments: opened.append(str(arguments[0])) if event == 'open' else None)
    save.write_bytes(part)
    beside.write_bytes(note)
    state()
    require({str(save), str(beside)} <= set(opened), 'the open of an admitted save was not seen')
    held = next(iter(Captures(None, None, []).reserved['hashes']))
    for refused in (dict(row, recipe='revolve-thin'), dict(row, sha256=held)):
        write(roster, {'training_only': True, 'qualification': False, 'roster': [refused]})
        opened.clear()
        state()
        require(opened and not {str(save), str(beside)} & set(opened), 'the job identity opened a refused save')
    return len(names)


# a returned roster must extend the verified worker inputs without replacing them
def CheckReturnGate(Folder):
    Retained = Folder / "RetainedGate.json"
    Returned = Folder / "ReturnedGate.json"
    Options = SimpleNamespace(exposure_store=None, intake=None, captures=[Retained])
    for Target in (Retained, Returned):
        Entry = dict(recipe="holdout", file=str(Target.with_suffix(".SLDPRT")), sha256="d" * 64,
                     measurement="a" * 64, role="training", scope="training_audit")
        write(Target, dict(training_only=True, qualification=False, roster=[Entry]))
    Identity = {"returned": digest([DecisionWorker.Hash(Returned), GapIntake.retained([], Returned)])}
    Original = DecisionWorker.DecisionGate(Options, None, {})
    Combined = DecisionWorker.DecisionGate(Options, Returned, Identity)
    require(len(Original.frozen) == 1 and len(Combined.frozen) == 2, "worker lost a roster")
    require(Original.frozen.items() <= Combined.frozen.items(), "the original refusal changed")
    Returned.write_bytes(Returned.read_bytes() + b" ")
    try:
        DecisionWorker.DecisionGate(Options, Returned, Identity)
    except ValueError as Error:
        require("a returned save changed" in str(Error), "wrong reason for rejecting the changed roster")
    else:
        raise ValueError("the worker accepted a changed returned roster")


# the integration check exercises the worker through its queue and publication boundaries
def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--reader-root', type=Path, required=True)
    parser.add_argument('--reader-revision', required=True)
    parser.add_argument('--ranking', type=Path, required=True)
    parser.add_argument('--selection', type=Path, required=True)
    parser.add_argument('--intake', type=Path, required=True)
    parser.add_argument('--captures', type=Path, action='append', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.reader_root / 'src'))
    import convert
    require(Path(convert.__file__).resolve().is_relative_to(args.reader_root.resolve()), 'the pinned reader was not imported')
    root, args.intake = args.output.resolve(), args.intake.resolve(strict=True)
    root.mkdir(parents=True, exist_ok=False)
    CheckReturnGate(root)
    chosen, lone = fixture(root, read(args.ranking), read(args.selection), args.intake)
    store, reserved = root / 'store', sorted(chosen[1][1]['usable_sources'])
    exposure = ExposureStore(str(root / 'Exposure.sqlite3'))
    exposure.Reserve('decision-check', ['archive:' + pin for pin in (*reserved, lone)], 'validation:decision-check')
    exposure.close()
    write(root / 'Reserved.json', [str(args.intake / 'Parts' / (pin + '.SLDPRT')) for pin in (*reserved, lone)])
    held = root / 'Exposure.sqlite3'
    argv = command(args, root / 'reports', root / 'Reserved.json', exposure=held)
    (root / 'guard').mkdir()
    write(root / 'Gap.json', {'selection': str(root / 'Selection.json'), 'ranking': str(root / 'Ranking.json'), 'store': str(store),
                              'stop_marker': str(root / 'guard' / 'Stop.json'), 'timeout_seconds': 1200, 'workers': dict.fromkeys(QUEUED, argv)})
    queued, items = argv, inputs(root / 'Gap.json')[2]
    passed = []
    def ok(message):
        passed.append(message)
        print(message, flush=True)
    wake = [sys.executable, '-X', 'utf8', '-B', str(HERE / 'GapProgress.py'), '--config', str(root / 'Gap.json'), 'wake']

    process = subprocess.Popen(wake, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8')
    def running():
        session = ledger(store)[1]
        return session if session and session[0] == items[0]['id'] else None
    _, victim = wait_for(running, 'the first decision did not start', 120)
    os.kill(victim, signal.SIGTERM if sys.platform == 'win32' else signal.SIGKILL)
    process.communicate(timeout=120)
    def renamed(index, command_line):
        """The queue's name for the same gap under another command."""
        worker = digest([GapIntake.fingerprint(command_line, folders=False), GapIntake.dependencies(command_line)])
        return 'gap-' + digest(dict(items[index]['identity'], worker=worker)), command_line, worker
    def direct(index, result, argv, name=None, **given):
        item = items[index]
        job, named, worker = name or (item['id'], queued, item['identity']['worker'])
        env = dict(os.environ, GAP_JOB=job, GAP_COMMAND=json.dumps(named), GAP_INDEX=str(item['rank']), GAP_PHASE='', GAP_WORKER=worker, GAP_RULE_KEY='',
                   GAP_RERUN='', GAP_SELECTION=str(root / 'Selection.json'), GAP_RANKING=str(root / 'Ranking.json'), GAP_RESULT=str(root / result), **given)
        return subprocess.run(argv, env=env, capture_output=True, encoding='utf-8', timeout=1200)
    def interrupted():
        return (direct(2, 'interrupted.json', command(args, root / 'interrupted', 'interrupt', exposure=held)), sorted((root / 'interrupted').glob('gap-*')),
                sorted((root / 'interrupted').glob('.pending-*/Decision.json')), direct(2, 'resumed.json', command(args, root / 'interrupted', exposure=held)))
    (root / 'late').mkdir()
    good = next(row for path in args.captures for row in read(path)['roster'] if row['scope'] == 'parent_audit' and 'revolve' not in row['file'])
    added = root / 'late' / Path(good['file']).name
    write(root / 'late/Manifest.json', {'training_only': True, 'qualification': False, 'roster': [dict(good, file=str(added))]})
    tardy = command(argparse.Namespace(**dict(vars(args), captures=[root / 'late/Manifest.json'])), root / 'late/reports')
    before = renamed(4, tardy)
    for name in (added.name, 'measurements.json'):
        added.with_name(name).write_bytes(Path(good['file']).with_name(name).read_bytes())
    without = command(args, root / 'bare', captures=False)
    plain = renamed(6, without)
    # These runs do not touch the queue, so they share its waiting time.
    pool = ThreadPoolExecutor(3)
    late = pool.submit(direct, 4, 'late.json', tardy, before)
    repeats = [pool.submit(direct, index, f'repeat-{index}.json', command(args, root / 'repeat', exposure=held)) for index in range(2, 6)]
    stopped = pool.submit(interrupted)
    bare = pool.submit(direct, 6, 'bare.json', without, plain)
    for _ in items:
        finished = subprocess.run(wake, capture_output=True, encoding='utf-8', timeout=1200)
        require(finished.returncode == 0, 'wake failed: ' + finished.stderr[-1500:])
        if all(ledger(store)[0].get(item['id'], ('queued',))[0] not in ('queued', 'running') for item in items):
            break
    jobs = ledger(store)[0]
    require(set(jobs) == {item['id'] for item in items} and all(row[1] == 1 for row in jobs.values()), 'a job was lost or ran twice: ' + json.dumps(jobs))
    require(jobs[items[0]['id']][0] == 'waiting_evidence' and not (root / 'reports' / items[0]['id'][:24]).exists(), 'the killed worker was not held')
    ok('worker killed during a decision: the job was held with no report, and the queue went on')
    state, _, reason = jobs[items[1]['id']]
    require(state == 'waiting_evidence' and 'exposure store reserves it' in reason and 'intercepted' not in reason, 'reserved gap was not refused: ' + reason)
    ok(f'a gap whose {len(reserved)} usable part(s) are reserved was refused before any open')

    state, _, reason = jobs[items[7]['id']]
    require(state == 'waiting_evidence' and lone[:16] in reason and 'exposure store reserves it' in reason
            and not (root / 'reports' / items[7]['id'][:24]).exists(), 'a gap with one refused part was decided from the others: ' + reason)
    ok(f"a gap with 1 of {len(chosen[7][1]['usable_sources'])} usable parts reserved was held, not decided from the rest")

    reports = {}
    for item, (_, gap) in zip(items[2:7], chosen[2:7]):
        state, _, reason = jobs[item['id']]
        folder = root / 'reports' / item['id'][:24]
        require(folder.is_dir() and 'The gap stays open' in reason, item['decision'] + ' wrote no report: ' + reason)
        report = reports[item['id']] = read(folder / 'Decision.json')
        require(state == ('waiting_evidence' if report['status'] == 'unresolved' else 'completed'), 'outcome differs from the report: ' + reason)
        require(report['gap'] == gap['gap'] and report['gap_status'] == 'open' and report['capture_authorized'] is False
                and report['native_acceptance'] == 'not_established', 'the report claims too much')
        for request in [c['request'] for c in report['finding'].get('controls', [report['finding']]) if c.get('request')] + [
                report['finding'][k] for k in ('draft',) if report['finding'].get(k)]:
            body = {k: v for k, v in request.items() if k != 'request_sha256'}
            require(request['native_run'] == 'not_run' and request['capture_authorized'] is False and digest(body) == request['request_sha256'],
                    'a request is not frozen or claims a native run')
        ok(f"{item['decision']}: {report['status']}; {report['summary'][:180]}")
    require(reports[items[6]['id']]['decision'] == 'missing_primitive', 'the last fixture gap must be the altered owner')

    for run in (*(r.result() for r in repeats), bare.result(), late.result()):
        require(run.returncode == 0, 'direct run failed: ' + run.stderr[-1500:])
    for item in items[2:6]:
        first, again = (root / name / item['id'][:24] for name in ('reports', 'repeat'))
        require(all((first / n).read_bytes() == (again / n).read_bytes() for n in REPORTS), item['decision'] + ' reports differ when repeated')
    ok('each decision run again gave byte-identical JSON and Markdown reports')

    first, published, pending, resumed = stopped.result()
    require(first.returncode == 97 and not published and pending and resumed.returncode == 0
            and (root / 'interrupted' / items[2]['id'][:24]).is_dir(), 'an interrupted report was published or could not be repeated: ' + resumed.stderr[-800:])
    ok('a worker stopped between its two report files published nothing, and the same output then completed')
    result = read(root / 'bare.json')
    drafted = read(root / 'bare' / plain[0][:24] / 'Decision.json')
    require(result['outcome'] == 'completed' and drafted['status'] == 'draft' and drafted['finding']['draft']['member'].startswith('InsertRib')
            and drafted['finding']['draft']['native_run'] == 'not_run' and all(v['value'] is None for v in drafted['finding']['draft']['arguments'].values()),
            'the draft is missing or invents a value: ' + result['reason'])
    ok('a record no recipe or program can author gave a documented draft with open arguments, marked not run')
    ok(f'the roster gate refused {refusals(args, root)} bad rows, and opened no part for a reserved or misplaced one')
    result = read(root / 'late.json')
    require(result['outcome'] == 'waiting_evidence' and 'changed after this job was named' in result['reason'] and not (root / 'late/reports').exists(),
            'a job used a save that arrived after it was named: ' + result['reason'])
    ok(f'a save that arrived after its job was named gave no report, and {changed_saves(args, root)} changes during a run each ended it')
    returned_saves(args, root, items[2], direct, queued)
    ok('a returned save changed only the name of its own job; a changed save, an unnamed roster and a lost roster each gave no report')
    partial_evidence(args, root)
    ok('a field missing from one record proved nothing, and a gap with one unmatched record stayed undecided')
    read_store(root)
    ok('reading the exposure store kept every job name, and a new reservation changed it')
    ok(f'the job identity pins all {pinned_tools(root)} files a decision reads, and the state of every listed save')
    recipe, lost = altered_controls(args, root)
    ok(f'{recipe} was complete, and each of {lost} lost, changed or reserved controls was reported missing')
    folder_contents(args)
    ok('saved lights, history items, a new folder name, changed fields and a lost field each counted as stored content')
    aside, total = folders(args, root / 'folders')
    ok(f"{len(aside)} of {total} folder gaps equal an unused folder and were set aside: {', '.join(sorted(aside))}")
    require(not subprocess.check_output(['git', '-C', str(args.reader_root), 'status', '--porcelain'], encoding='utf-8').strip(), 'the reader checkout changed')
    ok('the pinned reader is unchanged')
    print(json.dumps({'result': 'PASS', 'passed': len(passed), 'platform': sys.platform, 'native_acceptance': 'not_established'}, indent=2))


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--guard-worker':
        guarded_worker(*sys.argv[2:])
        sys.exit(0)
    try:
        main()
    except Exception as error:
        import traceback
        traceback.print_exc()
        print(json.dumps({'result': 'FAIL', 'error': str(error)[:2000]}), file=sys.stderr)
        sys.exit(1)
