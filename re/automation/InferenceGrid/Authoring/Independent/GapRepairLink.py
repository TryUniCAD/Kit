# SPDX-License-Identifier: MIT
"""Link one gap to a recorded registry reader repair without running or closing it."""
import argparse
from argparse import Namespace
from copy import deepcopy
from functools import partial
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from GapProgress import (Ledger, RULE, checkpoint, hash_file, intact, job_directory,
                         read, reported)
import GapIntake
from ReaderStopWorker import Gate
from Records import digest
from RepairReader import NATIVE, READER_CLASS, ReaderPin
from RepairTickets import Identity, Publish, Read
from RepairVerification import Git, Sha
from Supervisor import Busy, lock
from TypedStops import excluded, reservations

ROOT = Path(__file__).resolve().parents[5]
LABEL = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9_-]*')
FORBIDDEN = re.compile(r'holdout|hidden|canary|reserved|quarantine|revol|(?<![a-z0-9])(?:v8|p05)(?![a-z0-9])', re.I)


SETTLED = 3


class Settled(ValueError):
    """A refusal that rests only on recorded inputs, so the same inputs always give it again. The state of a file never settles one."""


def require(ok, reason, error=ValueError):
    if not ok:
        raise error(reason)


def reserved_now(path):
    """Read every reservation again. Nothing keeps one between two proofs."""
    names = read(path) if path else []
    require(isinstance(names, list) and all(isinstance(n, str) and n for n in names), 'invalid reserved list')
    return dict(reservations(), names=names)


def forbidden(text, reserved):
    names = '|'.join(map(re.escape, reserved['names']))
    return bool(FORBIDDEN.search(text) or names and re.search(rf'(?<![a-z0-9])(?:{names})(?![a-z0-9])', text, re.I))


def safe(source, pin, reserved, error=Settled):
    require(pin not in reserved['hashes'] and not forbidden(str(source), reserved)
            and not excluded(source, reserved), 'reserved source', error)


def checkout_copy(repo, raw):
    """Map a path recorded in any checkout to this one; the caller still checks tracking and hash."""
    recorded = repo / raw
    if recorded.is_relative_to(repo) and recorded.exists():
        return recorded
    parts = [part for part in raw.split('/') if part]
    require('..' not in parts, 'source is redirected or not tracked in the source checkout')
    return next((path for path in (repo.joinpath(*parts[i:]) for i in range(1, len(parts))) if path.is_file()), recorded)


class Intake:
    """Prove that a ranked source is the exact copy the configured intake pinned for the current batch."""
    def __init__(self, value, batch):
        self.folder, self.state = GapIntake.settings(value)
        self.batch, self.gate = batch, Gate(None, self.state)

    def owns(self, raw):
        return Path(raw).is_absolute() and Path(raw).is_relative_to(self.state)

    def prove(self, path, pin, reserved):
        current = read(self.state / 'Current.json')
        require(current.get('batch') == self.batch, 'intake batch changed after the ranking was read')
        require(path.name == pin + '.SLDPRT' and path.parent.name == 'Parts' and path.parents[1].name.startswith('Reads-')
                and path.parents[2] == self.state, 'source is not a part copy of the configured intake')
        # Copies are named by hash, so only the names the parts arrived under can show that one is reserved.
        for name, found in current['files'].items():
            if found == pin:
                safe(self.folder / name, pin, reserved)
        self.gate.admit(pin, self.state / 'Parts' / path.name)
        require(path.resolve(strict=True) == path and path.is_file(), 'intake source is redirected or not a regular file')
        require(hash_file(path) == pin, 'source hash changed: ' + path.name)


def originals(args, paths, ranking, item, reserved):
    # A new gate reads the reserved repository parts again for each proof.
    repo, intake = args.repo, Intake(args.intake, paths['ranking'].parent.name) if args.intake else None
    hashes = item['identity']['sources']
    require(hashes, 'gap has no recorded sources')
    for pin in hashes:
        part = ranking['parts'].get(pin, {})
        require(part.get('split') not in ('holdout', 'quarantine', 'reserved')
                and not part.get('reserved') and pin not in reserved['hashes'], 'reserved source', Settled)
        paths = part.get('paths') or []
        require(paths, 'gap source lacks a tracked path')
        for name in paths:
            raw = str(name).replace('\\', '/')
            safe(raw, pin, reserved)
            if intake and intake.owns(raw):
                intake.prove(Path(raw), pin, reserved)
                continue
            local = checkout_copy(repo, raw)
            path = local.resolve(strict=True) if local.exists() else local.resolve()
            safe(path, pin, reserved, ValueError)
            require(path == local and path.is_relative_to(repo) and path.suffix.lower() == '.sldprt',
                    'source is redirected or not tracked in the source checkout')
            result = Git(repo, 'ls-files', '--error-unmatch', '--', ':(literal)' + path.relative_to(repo).as_posix(), check=False)
            require(result.returncode == 0, 'source is not tracked: ' + path.name)
            require(path.is_file() and hash_file(path) == pin, 'source hash changed or file is missing: ' + path.name)


def ledger_result(ledger, row, reserved):
    require(row['result'], 'gap job has no finished report')
    ledger.verify_object(row['result'])
    result = read(ledger.objects.path(row['result']))
    for entry in result['evidence']:
        path = Path(entry['path'])
        if path.suffix.lower() in NATIVE:
            safe(path, entry['sha256'], reserved)
            safe(path.resolve(), entry['sha256'], reserved, ValueError)
    require(intact(ledger, row), 'gap report evidence is stale or changed')
    return result


def investigation(gap, receipts):
    available = {a['sha256'] for receipt in receipts.values() for a in receipt['archives']}
    hits = set(gap['reproduced_on']) & available
    require(hits, 'no reproducing source in the isolated registry')
    details = {key: gap.get(key) for key in ('stage', 'reason', 'owner', 'field')}
    require(len(json.dumps(details)) <= 8192, 'oversized ranked investigation details')
    examples = []
    for group in gap['groups']:
        example = group['example']
        pin = example.get('sha256')
        if pin not in hits or pin not in group.get('source_sha256', []):
            continue
        stop = example.get('stop') or {}
        frame = stop.get('reader_frame') or {}
        pos = stop.get('position') or {}
        if not isinstance(frame, dict) or not isinstance(pos, dict):
            continue
        module, line = frame.get('module'), frame.get('line')
        if not (frame.get('origin') == 'reader' and isinstance(module, str) and len(module) <= 256
                and re.fullmatch(r'src/convert/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+[.]py', module)
                and type(line) is int and 0 < line < 10000000):
            continue
        location = dict(sha256=pin, module=module, line=line)
        start, offset = pos.get('record_start'), pos.get('stream_offset')
        stream = pos.get('stream')
        if (type(start) is int and type(offset) is int and 0 <= start <= offset < 2**63
                and isinstance(stream, str) and re.fullmatch(r'[A-Za-z0-9_ /-]{1,128}', stream)):
            location.update(stream=stream, record_start=start, stream_offset=offset)
        examples.append(location)
        if len(examples) == 3:
            break
    return dict(details, reproduced_on=sorted(hits), examples=examples)


def reader_cause(ledger, row, item, ranked, reserved):
    require(row['state'] == 'completed', 'investigate_reader requires a finished report naming a reader cause')
    result = ledger_result(ledger, row, reserved)
    reports = [e for e in result['evidence'] if Path(e['path']).name == 'ReaderStops.json']
    require(len(reports) == 1, 'finished report does not name a reader cause', Settled)
    report = read(reports[0]['path'])
    require(report.get('reviewed_roster_sha256') == item['pins'].get('reviewed_roster_sha256'),
            'investigation differs from the ranked rule roster')
    require(report.get('probe_scope') != 'sdk_baseline_only', 'baseline probes cannot establish a reviewed reader cause', Settled)
    require(report.get('schema_version') == 1 and report.get('reader_revision') == item['pins']['reader_revision']
            and report.get('reader_edited') is False and report.get('capture_authorized') is False,
            'investigation report differs from the pinned offline reader')
    matches = [g for g in report['gaps'] if all(g.get(k) == ranked.get(k) for k in ('gap', 'stage', 'reason', 'owner', 'field'))]
    require(len(matches) == 1, 'investigation report names another gap')
    gap = matches[0]
    cause = gap['likely_cause']
    hits = set(gap['reproduced_on'])
    frames = []
    for group in gap['groups']:
        example = group['example']
        frames += [(example.get('stop') or {}).get('reader_frame'), (example.get('finding') or {}).get('emitted_by')]
        frames += [row['built_by'] for row in example.get('document', [])]
    reader_origin = any(isinstance(frame, dict) and frame.get('origin') == 'reader' for frame in frames)
    require(gap.get('gap_status') == 'open' and hits and hits <= set(ranked['usable_sources'])
            and cause.get('status') == 'hypothesis' and isinstance(cause.get('statement'), str)
            and cause['statement'].strip() and cause.get('evidence') and reader_origin,
            'finished report does not name a reader cause reproduced on a gap source', Settled)
    return cause['statement'], reports[0]['sha256'], hits, gap


def registry_file(output, path):
    require(path == path.resolve(strict=True) and path.is_relative_to(output) and path.is_file(),
            'missing or redirected registry evidence')
    return path


CAPTURE_TOOLS = 're/automation/CaptureTools'
RECIPE_SPECS = 're/automation/FeatureRecipeSpecs.json'
RECIPE_DATA = CAPTURE_TOOLS + '/Catalogue/Recipes/'
COMPILE_CASES = """
import json
import sys

sys.path.insert(0, sys.argv[1])
from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid

cases = json.load(sys.stdin)
json.dump({role: ValidateSolid(case) for role, case in cases.items()}, sys.stdout, allow_nan=False)
"""


def registry_settings(args):
    path = args.registry_config
    raw = path.read_bytes()
    if args.registry_sha256 is not None:
        require(path.is_absolute() and path.resolve(strict=True) == path and path.is_file()
                and sha256(raw).hexdigest() == args.registry_sha256, 'registry configuration pin differs')
    return json.loads(raw)


def owner_settings(args):
    settings = registry_settings(args)
    if not {'owner_repo','capture_revision','reviewed_capture_trees'}.intersection(settings):
        return None
    require(isinstance(settings.get('owner_repo'), str) and isinstance(settings.get('capture_revision'), str),
            'configure both owner_repo and the full capture_revision in the trusted registry settings')
    require(args.registry_sha256 is not None, 'owner compiler requires an independent registry pin')
    root = Path(settings['owner_repo'])
    require(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
            'owner_repo must be the canonical absolute path of the trusted capture checkout')
    revision = Sha(settings['capture_revision'])
    mapping = settings.get('reviewed_capture_trees', {})
    require(isinstance(mapping, dict), 'invalid reviewed capture trees')
    guard = Path(settings['guard'])
    require(guard.is_absolute() and guard.resolve(strict=True) == guard, 'invalid guard path')
    raw = guard.read_bytes()
    require(sha256(raw).hexdigest() == settings['guard_sha256'], 'registry guard changed')
    bound = json.loads(raw)
    require(bound['capture_revision'] == revision, 'guard names a different owner revision')
    if mapping:
        history = {row['revision'] for row in bound['registry_revision_history']}
        for stamp, historical in mapping.items():
            require(Sha(stamp) == stamp and Sha(historical) == historical and historical in history,
                    'capture revision outside the configured guard history')
    return root, revision, mapping, args.registry_sha256


def owner_git(root, *argv):
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith('GIT_')}
    return subprocess.run(['git', '--no-replace-objects', '--no-lazy-fetch', '-c', 'core.fsmonitor=false',
                           '--no-optional-locks', '-C', str(root), *argv], env=env, check=True,
                          capture_output=True, encoding='utf-8', timeout=60).stdout


def clean_owner(root, revision):
    require(Path(owner_git(root, 'rev-parse', '--show-toplevel').strip()) == root
            and owner_git(root, 'rev-parse', 'HEAD').strip() == revision,
            'owner checkout is at the wrong root or capture revision')
    require(not owner_git(root, 'status', '--porcelain', '--untracked-files=normal'),
            'owner checkout has modified, staged or untracked files')


def copy_owner_compiler(root, revision, shadow):
    entries = owner_git(root, 'ls-tree', '-rz', revision, '--', CAPTURE_TOOLS, RECIPE_SPECS)
    for entry in entries.rstrip('\0').split('\0'):
        info, name = entry.split('\t', 1)
        path = Path(name)
        if not (path.suffix == '.py' or name == RECIPE_SPECS
                or path.suffix == '.json' and name.startswith(RECIPE_DATA)):
            continue
        require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == name,
                'invalid pinned owner compiler path')
        mode, kind, oid = info.split()
        source = root / path
        require(kind == 'blob' and mode in ('100644', '100755') and source.resolve(strict=True) == source
                and source.is_file(), 'owner compiler input is missing or redirected: ' + name)
        raw = source.read_bytes()
        require(sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() == oid,
                'owner compiler input differs from its pinned Git blob: ' + name)
        target = shadow / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)


def compile_cases(repo, configured, owner, tools, cases):
    if configured is None:
        from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
        return {role: ValidateSolid(case) for role, case in cases.items()}
    root, revision, mapping, _ = configured
    require(owner == revision, 'registry owner revision differs from the configured capture revision')
    clean_owner(root, revision)
    recorded = mapping.get(tools, revision)
    if recorded != revision:
        require(owner_git(root, 'merge-base', recorded, revision).strip() == recorded,
                'historical tools are not from an owner ancestor')
    tree = f'{recorded}:{CAPTURE_TOOLS}'
    require(owner_git(repo, 'rev-parse', '--verify', tree).strip() ==
            owner_git(root, 'rev-parse', '--verify', tree).strip() == tools,
            'recorded capture tools differ from the pinned owner CaptureTools tree')
    with TemporaryDirectory(prefix='gap-owner-') as folder:
        shadow = Path(folder)
        copy_owner_compiler(root, revision, shadow)
        env = {key: value for key, value in os.environ.items()
               if key.upper() in {'SYSTEMROOT', 'WINDIR', 'TEMP', 'TMP', 'TMPDIR'}}
        run = subprocess.run([sys.executable, '-I', '-S', '-B', '-X', 'utf8', '-c', COMPILE_CASES,
                              str(shadow / 're' / 'automation')], cwd=shadow, env=env,
                             input=json.dumps(cases, allow_nan=False), capture_output=True,
                             encoding='utf-8', timeout=60)
    require(run.returncode == 0, 'pinned owner compiler refused the replay cases: ' + run.stderr.strip()[-600:])
    clean_owner(root, revision)
    return json.loads(run.stdout)


def registry_recipe(output, item, hits, reserved, compiler):
    from CaptureTools.Catalogue.Recipes.FixedChamferRegistry import KChamferStudyPairs

    choices = []
    missing_tools = False
    for path in sorted((output / 'Plans').glob('*.json')):
        recipe = path.stem
        if item['recipe'] and recipe != item['recipe']:
            continue
        if not LABEL.fullmatch(recipe) or forbidden(recipe, reserved) or recipe in KChamferStudyPairs:
            continue
        raw = registry_file(output, path).read_bytes()
        plan = json.loads(raw)
        cases = plan.get('cases')
        if plan.get('recipe') != recipe or 'error' in plan or not isinstance(cases, dict) or not cases:
            continue
        receipts = {}
        primary = None
        for role, case in sorted(cases.items()):
            if not LABEL.fullmatch(role) or case.get('recipe') != recipe:
                break
            receipt_path = output / 'Captures' / recipe / (role + '.json')
            if not receipt_path.is_file():
                break
            data = registry_file(output, receipt_path).read_bytes()
            receipt = json.loads(data)
            receipts[receipt_path.relative_to(output)] = receipt
            if primary is None and any(a['sha256'] in hits for a in receipt.get('archives', [])):
                primary = role
        else:
            if primary is not None:
                if any('capture_tools' not in r for r in receipts.values()):
                    missing_tools = True
                    continue
                tools = {Sha(r['capture_tools']) for r in receipts.values()}
                require(len(tools) == 1 and all(r.get('archives') and 'native_rejection' not in r for r in receipts.values()),
                        'recorded capture does not match the replay cases or tools')
                tools = tools.pop()
                if compiler is not None:
                    compiled = compiler(tools, cases)
                    require(all(r.get('case') == compiled[p.stem] for p, r in receipts.items()),
                            'recorded capture does not match the replay cases or tools')
                choices.append((path.relative_to(output), raw, cases, primary, tools, receipts))
    if not choices and missing_tools:
        raise Settled('a matching registry recipe has a receipt without recorded capture tools')
    require(len(choices) == 1, 'registry needs exactly one recorded recipe and complete replay plan matching a gap source', Settled)
    return choices[0]


def copy_evidence(source, stage, target, receipts, allowed, reserved):
    copied = {}
    for path, receipt in receipts.items():
        names = set()
        for archive in receipt['archives']:
            origin = Path(archive['path'])
            name, pin = archive['file'], archive['sha256']
            safe(origin, pin, reserved)
            safe(name, pin, reserved)
            require(name not in names and name == Path(name).name and Path(name).suffix.lower() in NATIVE
                    and origin.suffix.lower() in NATIVE and origin.is_relative_to(source / 'Batches'),
                    'archive is not a unique native file in registry Batches')
            names.add(name)
            require(pin in allowed, 'archive digest is outside the gap source allowlist', Settled)
            relative = registry_file(source, origin).relative_to(source)
            if relative not in copied:
                data = origin.read_bytes()
                copied[relative] = sha256(data).hexdigest()
                (stage / relative).parent.mkdir(parents=True, exist_ok=True)
                (stage / relative).write_bytes(data)
            require(copied[relative] == pin, 'recorded registry source hash changed')
            archive['path'] = str(target / relative)
        receipt.pop('repair_evidence', None)
        Publish(stage / path, receipt)
    return copied


DISPATCH_FILES = {'Accepted.json', 'Ready.json', 'DispatchState.json', 'Dispatch.log',
                  'Dispatch.lock', 'DispatchFailures.jsonl', 'ProviderRetry.json', 'Integrate.lock', 'RecipeRuns.json', 'RecipeRuns.lock',
                  'ReaderBaselineCache.sqlite3'}


def manifest(output, identity):
    # Only known dispatcher and integration outputs may change after publication.
    require(output.is_dir() and output.resolve(strict=True) == output, 'missing or redirected repair output')
    entries = {}
    for path in sorted(output.rglob('*')):
        require(path.resolve(strict=True) == path, 'redirected isolated repair file')
        relative = path.relative_to(output)
        parts = relative.parts
        if parts[0] == 'Repairs' and (
            (len(parts) == 2 and parts[1] in DISPATCH_FILES and path.is_file())
            or (parts in (('Repairs', 'Attempts'), ('Repairs', 'Attempts', identity), ('Repairs', 'Usage')) and path.is_dir())
            or (len(parts) == 3 and parts[1] == 'Usage' and path.is_file()
                and re.fullmatch(re.escape(identity) + '-[1-9][0-9]*[.]json', parts[2]))
            # a dispatcher killed while it replaced one of its files leaves the temporary copy
            or (parts[1:-1] in ((), ('Usage',), ('Attempts', identity)) and path.is_file()
                and re.fullmatch('tmp[a-z0-9_]{8}', parts[-1]))
            or (len(parts) == 4 and parts[1:3] == ('Attempts', identity) and path.is_file()
                and re.fullmatch(r'Verified[.]json|[1-9][0-9]*[.](?:log|ReaderEvidence[.]json)', parts[3]))
        ):
            continue
        require(path.is_file() or path.is_dir(), 'invalid isolated repair entry')
        entries[relative.as_posix()] = None if path.is_dir() else hash_file(path)
    return entries


def current_gap(ledger, item, all_items, paths, reserved):
    require(not paths['stop_marker'].exists(), 'gap is held by the stop marker')
    job = item['id']
    current_item = ledger.db.execute('SELECT snapshot FROM gap_items WHERE id=?', (job,)).fetchone()
    require(current_item and current_item['snapshot'] == item['snapshot'], 'gap snapshot is stale in this store')
    row = ledger.db.execute('SELECT * FROM jobs WHERE id=?', (job,)).fetchone()
    require(row and row['state'] in ('queued', 'completed'), 'gap is held, running or not initialized')
    for rule in all_items:
        if rule['gap'] == item['gap'] and rule['decision'] == RULE:
            replay = ledger.db.execute("SELECT * FROM jobs WHERE id=? AND state='completed'", (rule['id'],)).fetchone()
            if replay and ledger_result(ledger, replay, reserved)['outcome'] == 'completed':
                raise ValueError('gap already closed by its original-part replay')
    return row


def pin(config, output):
    return ReaderPin(Namespace(registry_config=config, output=output))


def current_pin(args, output, item):
    if args.registry_sha256 is None:
        reader, revision = pin(args.registry_config, output)
    else:
        settings = registry_settings(args)
        require(Path(settings['output']).resolve() == output, 'registry output changed')
        reader = Path(settings['reader']).resolve(strict=True)
        revision = Sha(settings['reader_revision'])
    require(revision == item['pins']['reader_revision'] and Git(reader, 'rev-parse', 'HEAD').stdout.strip() == revision
            and not Git(reader, '--no-optional-locks', 'status', '--porcelain').stdout,
            'gap or checkout differs from the configured reader pin')
    return reader, revision


def registry_owner(args, output):
    summary = read(registry_file(output, output / 'Summary.json'))
    require(summary.get('state') in ('stopped', 'drained'), 'registry snapshot is not stopped or drained')
    owner = Sha(summary['revision'])
    require(Git(args.repo, 'cat-file', '-t', owner, check=False).stdout.strip() == 'commit',
            'registry owner revision is not a recorded local commit')
    return owner


def ticket_basis(ledger, row, item, ranked, reserved):
    observation = None
    message, report, hits = ranked['reason'], None, set(ranked['usable_sources'])
    if item['decision'] == 'investigate_reader':
        message, report, hits, observation = reader_cause(ledger, row, item, ranked, reserved)
    elif row['state'] == 'completed':
        ledger_result(ledger, row, reserved)
    return row['state'], row['result'], message, report, hits, observation


def ticket_evidence(output, item, basis, reserved, compiler=None):
    _, _, message, report, hits, observation = basis
    chosen = registry_recipe(output, item, hits, reserved, compiler)
    released(output, chosen[0].stem)
    details = investigation(observation, chosen[-1]) if observation is not None else None
    return message, report, details, chosen


def released(output, recipe):
    require(recipe not in Read(output / 'Repairs' / 'Classes.json', {}).get('owner_holds', {}),
            'registry recipe is held by its owner', Settled)


def still_permitted(output, target, recipe, reserved):
    """An existing ticket is handed out again before every attempt, so its captures face the reservations of that moment."""
    require(not forbidden(recipe, reserved), 'reserved source', Settled)
    for path in sorted((target / 'Captures' / recipe).glob('*.json')):
        for archive in read(path)['archives']:
            safe(archive['file'], archive['sha256'], reserved)
            safe(Path(archive['path']).relative_to(target), archive['sha256'], reserved)
    released(output, recipe)


def compiler_pin(config):
    if config is None:
        return None
    return config[3]


def verify_binding(args, output, binding):
    configured = owner_settings(args)
    require(binding.get('compiler_pin') == compiler_pin(configured), 'owner compiler binding changed')
    if configured:
        require(registry_owner(args, output) == binding['owner_commit'] == configured[1],
                'registry owner changed after export')
        clean_owner(*configured[:2])
    released(output, binding['recipe'])


def export(args, output, target, folder, store, item, all_items, paths, pins, reserved):
    binding_path = folder / 'repair-ticket.json'
    require(binding_path.resolve() == binding_path, 'redirected repair binding')
    previous = Read(binding_path)
    data = paths['ranking'].read_bytes()
    require(sha256(data).hexdigest() == item['pins']['ranking_sha256'], 'ranking changed after it was read')
    ranking = json.loads(data)
    ranked = ranking['ranked'][item['rank']]
    require(set(ranked['usable_sources']) == set(item['identity']['sources']), 'gap contains reserved or unusable sources', Settled)
    with Ledger(store) as ledger:
        if target.exists():
            require(previous is not None, 'isolated repair output has no binding')
            # Reservations come first, so no passing state of the store or the output can hide one.
            originals(args, paths, ranking, item, reserved)
            still_permitted(output, target, previous['recipe'], reserved)
            current_gap(ledger, item, all_items, paths, reserved)
            reader, revision = current_pin(args, output, item)
            bound_ticket(target, previous, item, reader, revision)
            verify_binding(args, output, previous)
            require(reserved_now(args.reserved) == reserved, 'reserved list changed before export')
            return previous
        row = current_gap(ledger, item, all_items, paths, reserved)
        reader, revision = current_pin(args, output, item)
        originals(args, paths, ranking, item, reserved)
        basis = ticket_basis(ledger, row, item, ranked, reserved)
    job = item['id']
    configured = owner_settings(args)
    owner = registry_owner(args, output)
    compiler = partial(compile_cases, args.repo, configured, owner)
    evidence = ticket_evidence(output, item, basis, reserved, compiler)
    message, report, details, (plan, raw, cases, role, tools, receipts) = evidence
    recipe = plan.stem
    receipt = Path('Captures') / recipe / (role + '.json')
    ticket = dict(recipe=recipe, case=receipts[receipt]['case'], cases=cases, stage='read', native_stage=None,
                  status='rejected' if item['decision'] == 'repair_tool' else 'partial', message=message, traceback=None,
                  receipt=receipt.as_posix(), native_receipt=None, measurements=None,
                  checker_output=None, retired_attempts=[], capture_tools=tools, owner_commit=owner,
                  reader_commit=revision, member=None, **{'class': READER_CLASS},
                  gap=dict(id=item['gap'], job=job, fingerprint=job[4:], source_hashes=sorted(item['identity']['sources']),
                           investigation_sha256=report))
    if details is not None:
        ticket['gap']['investigation'] = details
    target.parent.mkdir(parents=True, exist_ok=True)
    require(target.parent.resolve() == target.parent, 'redirected repair output parent')
    stage = target.with_name('.' + target.name)
    if stage.exists():
        require(stage.is_dir() and stage.resolve() == stage, 'redirected repair staging directory')
        shutil.rmtree(stage)
    stage.mkdir()
    try:
        archives = copy_evidence(output, stage, target, deepcopy(receipts), set(ranked['usable_sources']), reserved)
        (stage / 'Plans').mkdir()
        (stage / plan).write_bytes(raw)
        ticket['registry'] = dict(plan_sha256=sha256(raw).hexdigest(),
                                  receipts={p.stem: hash_file(stage / p) for p in receipts})
        ticket['id'] = Identity(ticket)
        ticket_path = stage / 'Repairs' / recipe / 'Ticket.json'
        Publish(ticket_path, ticket)
        Publish(stage / 'Repairs' / 'Classes.json', {'tickets': {recipe: ticket['id']}, 'classes': []})
        Publish(stage / 'RegistryQualification.json', dict(output=str(target), reader=str(reader), reader_revision=revision))
        binding = {'id': ticket['id'], 'recipe': recipe, 'reader_commit': revision, 'owner_commit': owner,
                   'output': str(target), 'registry_config': str(target / 'RegistryQualification.json'),
                   'ticket_sha256': hash_file(ticket_path), 'manifest_sha256': digest(manifest(stage, ticket['id']))}
        if configured:
            binding['compiler_pin'] = compiler_pin(configured)
        require(previous is None or previous == binding, 'gap already exported a different ticket')
        checkpoint(args.checkpoint_dir, 'ticket')
        with Ledger(store) as ledger:
            _, current_paths, current_items, current_pins, _ = reported(args.config)
            require(current_pins == pins and current_paths == paths and current_items == all_items
                    and current_pin(args, output, item) == (reader, revision), 'gap snapshot changed before export')
            row = current_gap(ledger, item, current_items, current_paths, reserved)
            current_basis = ticket_basis(ledger, row, item, ranked, reserved)
            require(repr(current_basis) == repr(basis), 'gap report changed before export')
            require(owner_settings(args) == configured, 'owner compiler settings changed before export')
            require(registry_owner(args, output) == owner, 'registry owner changed before export')
            if configured:
                clean_owner(*configured[:2])
            # Match all compiler inputs and the receipts it validated without compiling again.
            require(repr(ticket_evidence(output, item, current_basis, reserved)) == repr(evidence),
                    'registry evidence changed before export')
            for path, archive_pin in archives.items():
                require(hash_file(registry_file(output, output / path)) == archive_pin,
                        'recorded registry source hash changed before export')
            originals(args, paths, ranking, item, reserved)
            require(folder.resolve() == folder and binding_path.resolve() == binding_path
                    and Read(binding_path) == previous and target.resolve() == target and not target.exists()
                    and stage.resolve() == stage and stage.is_dir(), 'repair publication paths changed before export')
            # Last, because every proof above used these reservations.
            require(reserved_now(args.reserved) == reserved, 'reserved list changed before export')
            Publish(binding_path, binding)
            for attempt in range(20):
                try:
                    os.replace(stage, target)
                    break
                except PermissionError:
                    if attempt == 19:
                        raise
                    time.sleep(.1)
        return binding
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def bound_ticket(output, binding, item, reader, revision):
    identity, recipe = binding['id'], binding['recipe']
    settings = output / 'RegistryQualification.json'
    require(re.fullmatch(r'[a-f0-9]{24}', identity) and LABEL.fullmatch(recipe)
            and binding['output'] == str(output) and binding['registry_config'] == str(settings), 'invalid repair binding')
    entries = manifest(output, identity)
    path = f'Repairs/{recipe}/Ticket.json'
    require(entries.get(path) == binding['ticket_sha256'], 'exported repair ticket is missing or changed')
    require(digest(entries) == binding['manifest_sha256'], 'isolated repair manifest changed')
    ticket = read(output / path)
    require(ticket['id'] == identity == Identity({k: v for k, v in ticket.items() if k != 'id'})
            and ticket['gap']['job'] == item['id'] and ticket['gap']['id'] == item['gap']
            and ticket['reader_commit'] == binding['reader_commit'] == revision
            and ticket['owner_commit'] == binding['owner_commit'] and pin(settings, output) == (reader, revision),
            'different ticket, base revision or registry settings')
    return ticket, {p: h for p, h in entries.items() if p.startswith('Batches/') and h is not None}


def repair_outcome(repairs, binding, archives, attempts, idle):
    identity, recipe = binding['id'], binding['recipe']
    accepted = Read(repairs / 'Accepted.json', {})
    ready = Read(repairs / 'Ready.json', {}).get('repairs', {})
    require(accepted.keys() <= {identity} and ready.keys() <= {identity}, 'repair index names another ticket')
    rows = [('attempt', Read(repairs / 'Attempts' / identity / 'Verified.json')),
            ('accepted', accepted.get(identity)), ('ready', ready.get(identity))]
    proposal = None
    for state, row in rows:
        if row is None:
            continue
        require(row.get('recipes') == {recipe: identity} and row.get('ticket', identity) == identity,
                'repair outcome belongs to another ticket')
        require(row.get('base') == binding['reader_commit'] and row.get('owner_commit') == binding['owner_commit'],
                'repair outcome has a different base revision')
        candidate = Sha(row['commit'])
        require(row.get('reader_sha') == candidate and (proposal is None or proposal['candidate'] == candidate),
                'repair outcomes disagree about the reader candidate')
        attempt = row['attempt']
        require(type(attempt) is int and attempt > 0, 'invalid reader evidence attempt')
        evidence_path = repairs / 'Attempts' / identity / f'{attempt}.ReaderEvidence.json'
        require(row.get('reader_evidence') == str(evidence_path), 'reader evidence belongs to another ticket or attempt')
        evidence = read(registry_file(repairs, evidence_path))
        require(evidence.get('ticket') == identity and evidence.get('base') == binding['reader_commit']
                and evidence.get('owner') == binding['owner_commit'] and evidence.get('candidate') == candidate
                and evidence.get('native_files') == archives, 'reader evidence names a different ticket, base, candidate or archives')
        proposal = dict(status='repair_proposed_replay_needed', repair_stage=state, candidate=candidate,
                        reason='repair proposed; replay the original gap sources')
    if proposal:
        return proposal
    count = Read(repairs / 'DispatchState.json', {}).get(identity, 0)
    require(type(count) is int and count >= 0, 'invalid dispatcher attempt count')
    log = repairs / 'Dispatch.log'
    if count and log.exists():
        entries = re.split(r'(?m)^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ ', log.read_text(encoding='utf-8'))
        prefix = f'{identity} attempt {count} '
        entry = next((entry[len(prefix):] for entry in reversed(entries) if entry.startswith(prefix)), '')
        if entry.startswith('failed: '):
            return dict(status='repair_exhausted' if count >= attempts else 'repair_failed', attempt=count,
                        reason=entry.removeprefix('failed: ').strip() or 'dispatcher reported an attempt failure')
    if idle and count >= attempts:
        return dict(status='repair_exhausted', attempt=count,
                    reason='dispatcher is stopped with no attempts left and no finished attempt receipt')
    return dict(status='repair_pending', reason='dispatcher has not recorded a finished outcome')


def collect(args, output, target, folder, ledger, item, items, paths, pins, reserved):
    binding = Read(folder / 'repair-ticket.json')
    require(binding is not None, 'gap has no exported repair ticket')
    verify_binding(args, output, binding)
    current_gap(ledger, item, items, paths, reserved)
    reader, revision = current_pin(args, output, item)
    require(target.is_dir() and target.resolve() == target and (target / 'Repairs').resolve() == target / 'Repairs',
            'missing or redirected isolated repair output')
    repairs = target / 'Repairs'
    try:
        dispatch = link_lock(repairs / 'Dispatch.lock')
    except Busy:
        dispatch = None
    try:
        ticket, archives = bound_ticket(target, binding, item, reader, revision)
        outcome = repair_outcome(repairs, binding, archives, args.attempts, idle=dispatch is not None)
        result = dict(outcome)
        result.update(job=args.job, gap=ticket['gap']['id'], ticket=binding['id'], ticket_sha256=binding['ticket_sha256'],
                      base=binding['reader_commit'], source_hashes=ticket['gap']['source_hashes'],
                      native_acceptance='not_established')
        if result['status'] != 'repair_pending':
            checkpoint(args.checkpoint_dir, 'result')
            require(reported(args.config)[3] == pins and current_pin(args, output, item) == (reader, revision),
                    'gap snapshot changed during collection')
            current_gap(ledger, item, items, paths, reserved)
            bound_ticket(target, binding, item, reader, revision)
            require(repair_outcome(repairs, binding, archives, args.attempts, idle=dispatch is not None) == outcome,
                    'dispatcher outcome changed during collection')
            require(reserved_now(args.reserved) == reserved, 'reserved list changed during collection')
            verify_binding(args, output, binding)
            Publish(folder / 'repair-result.json', result)
        return result
    finally:
        if dispatch is not None:
            os.close(dispatch)


def link_lock(path):
    require(path.resolve() == path, 'redirected repair lock')
    return lock(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--registry-config', type=Path, required=True)
    parser.add_argument('--registry-sha256')
    parser.add_argument('--repo', type=Path, default=ROOT)
    parser.add_argument('--attempts', type=int, help='same attempt limit as the dispatcher (default: 2)', default=2)
    parser.add_argument('--reserved', type=Path, help='JSON list of further recipe names that must never enter a ticket')
    parser.add_argument('--checkpoint-dir', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('command', choices=('export', 'collect'))
    parser.add_argument('job')
    args = parser.parse_args()
    try:
        require(re.fullmatch(r'gap-[0-9a-f]{64}', args.job) and args.attempts > 0, 'invalid job id or attempt limit')
        reserved = reserved_now(args.reserved)
        registry = registry_settings(args)
        output = Path(registry['output']).resolve()
        args.repo = args.repo.resolve(strict=True)
        cfg, paths, items, pins, _ = reported(args.config)
        args.intake = cfg.get('intake')
        item = next((i for i in items if i['id'] == args.job), None)
        require(item is not None, 'gap job is stale or missing from the current ranking', Settled)
        require(item['decision'] in ('repair_tool', 'investigate_reader'), 'gap is held or not a reader repair decision')
        store = paths['store'].resolve(strict=True)
        target = store / 'gap-repairs' / args.job[:24]
        require(not target.is_relative_to(output) and not output.is_relative_to(target),
                'isolated repair output overlaps the original registry')
        folder = job_directory(store / 'gap-attempts', args.job, create=args.command == 'export')
        require(folder.is_dir() and folder.resolve() == folder, 'missing or redirected gap attempt directory')
        fd = link_lock(folder / 'repair-link.lock')
        try:
            if args.command == 'export':
                result = export(args, output, target, folder, store, item, items, paths, pins, reserved)
            else:
                with Ledger(store) as ledger:
                    result = collect(args, output, target, folder, ledger, item, items, paths, pins, reserved)
        finally:
            os.close(fd)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (Busy, OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error, subprocess.SubprocessError) as error:
        print('gap repair link refused: ' + str(error), file=sys.stderr)
        return SETTLED if isinstance(error, Settled) else 1


if __name__ == '__main__':
    sys.exit(main())
