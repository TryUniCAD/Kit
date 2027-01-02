# SPDX-License-Identifier: MIT
"""Design controlled saves for gaps that wait for evidence, queue them for the capture registry and return the results. Never captures."""
import argparse
from hashlib import sha256
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
from Records import digest

TOOLS = 're/automation/CaptureTools'
CONTRASTS = ('two baseline saves', 'one driving edit', 'unit change')
ACCEPT = ['every save reopens in a fresh process with no error or warning',
          'the target record is equal in both baseline saves apart from identities and times',
          'the edited setting reads back with its new value',
          'the inch save keeps the same system values as the baseline']
FALSIFY = ['a candidate field differs between the baseline saves', 'a candidate field changes in the inch save',
           'a candidate field changes with the driving edit, although the recipe stays the same']


class Refused(ValueError):
    pass


def require(value, message):
    if not value:
        raise Refused(message)


def content(path):
    """Read a file that another process may hold for a moment."""
    for attempt in range(20):
        try:
            return Path(path).read_bytes()
        except PermissionError:
            if attempt == 19:
                raise
            time.sleep(.05)


def pinned(path, pin):
    raw = content(path)
    require(sha256(raw).hexdigest() == pin, f'{path} differs from its recorded hash')
    return raw


def settings(cfg):
    """Return the queue settings, or None unless the configuration turns the queue on."""
    value = cfg.get('experiments')
    if value is None:
        return None
    if (not isinstance(value, dict) or set(value) - {'primitive_routes'} != {'enabled', 'queue', 'capture_budget', 'reserved', 'registry'}
            or type(value['enabled']) is not bool or type(value['capture_budget']) is not int or value['capture_budget'] < 1
            or not isinstance(value['registry'], dict) or set(value['registry']) != {'root', 'revision', 'output'}
            or any(not isinstance(p, str) or not Path(p).is_absolute()
                   for p in (value['queue'], value['reserved'], value['registry']['root'], value['registry']['output']))
            or not isinstance(value['registry']['revision'], str) or len(value['registry']['revision']) != 40
            or set(value['registry']['revision']) - set('0123456789abcdef')):
        raise ValueError('invalid experiment queue settings')
    routes = value.get('primitive_routes', {})
    if not isinstance(routes, dict) or any(
            not re.fullmatch('[a-f0-9]{64}', root) or not valid_recipe(recipe) for root, recipe in routes.items()):
        raise ValueError('primitive_routes must map gap roots to reviewed recipe names')
    return value if value['enabled'] else None


def valid_recipe(recipe):
    return isinstance(recipe, str) and bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._+-]{0,127}', recipe))


def route(chosen, root):
    return chosen.get('primitive_routes', {}).get(root)



def route_matches(request, chosen):
    if 'primitive_route' not in request:
        return True
    assigned = route(chosen, request['root'])
    return assigned == request['primitive_route'] or (
        'insert_candidate' in request and assigned == request['insert_candidate']['recipe'])


def records(folder):
    """Every published record of one queue folder. A record is content addressed, so an edited one is refused."""
    found = {}
    for path in sorted(Path(folder).glob('*.json')):
        value = json.loads(content(path))
        require(value.get('id') == digest({k: v for k, v in value.items() if k != 'id'}), f'{path} differs from its identity')
        found[value['id']] = value
    return found


def returned(cfg):
    """The roster of returned training saves for each gap state, as a path and hash. A roster lapses with its tools or a reservation."""
    chosen = settings(cfg)
    paths = sorted((Path(chosen['queue']) / 'Returned').glob('*.json')) if chosen else []
    if not paths:
        return {}
    from ReaderStopWorker import NAMES
    queue = Path(chosen['queue'])
    registry = Path(chosen['registry']['output'])
    reserved = content(chosen['reserved'])
    tools, excluded, found = tools_of(chosen), set(json.loads(reserved)), {}
    for path in paths:
        try:
            raw = content(path)
            value = json.loads(raw)
            name = value['request']
            require(re.fullmatch('[a-f0-9]{64}', name), 'invalid experiment request id')
            source = queue / 'Requests' / (name + '.json')
            if not source.exists():
                source = queue / 'Stale' / source.name
            request_raw = content(source)
            request = json.loads(request_raw)
            require(name == request['id'] == digest({k: v for k, v in request.items() if k != 'id'}),
                    'experiment request changed')
            require(request['capture_tools'] == tools and path.name == request['root'][:24] + '.json',
                    'different tools or return location')
            if not route_matches(request, chosen):
                continue
            if any(row['recipe'] in excluded or NAMES.search(row['recipe']) for row in request['experiments']):
                continue
            report = registry / 'Experiments' / source.name
            status_raw = content(report)
            status = json.loads(status_raw)
            require(status['state'] == 'captured' and status['request'] == name and status['capture_tools'] == tools,
                    'capture no longer current')
            expected = training_return(request, roster(request, status, registry))
            require(digest(value) == digest(expected) and content(report) == status_raw
                    and content(path) == raw and content(source) == request_raw,
                    'returned training evidence changed')
            found[request['root']] = str(path), sha256(raw).hexdigest()
        except (ValueError, KeyError, TypeError, AttributeError, OSError):
            continue
    require(content(chosen['reserved']) == reserved, 'reservations changed while checking returned training saves')
    return found


# cache only pinned training locations so repeated polling avoids rereading receipts
@lru_cache(maxsize=512)
def ReceiptInputs(path, identity, ExpectedHash):
    with open(path, 'rb') as stream:
        raw = stream.read(4 * 1024 * 1024 + 1)
    if len(raw) > 4 * 1024 * 1024:
        return ('oversize', identity), ()
    ActualHash = sha256(raw).hexdigest()
    if ActualHash != ExpectedHash:
        return ActualHash, ()
    try:
        return ActualHash, tuple((Entry['file'], Entry['path']) for Entry in json.loads(raw)['archives'])
    except (ValueError, KeyError, TypeError):
        return ActualHash, ()


# only training evidence under the configured registry can affect the wake signal
def EvidenceStamp(Batches, FilePath):
    try:
        if not FilePath.is_relative_to(Batches) or FilePath.resolve(strict=True) != FilePath or not FilePath.is_file():
            return None
        Details = FilePath.stat()
        return (Details.st_dev, Details.st_ino, Details.st_size, Details.st_mtime_ns, Details.st_ctime_ns)
    except (OSError, RuntimeError, ValueError):
        return None


# detect changes to the same saves that roster verification consumes without opening their contents
def TrainingStamps(Registry, Recipe, Training, Locations):
    Batches = Registry / 'Batches'
    Archives = {state_of(Path(Label).stem.removeprefix(Recipe + '-solidworks-')): (Label, Path(Location))
                for Label, Location in Locations}
    Stamps = []
    for Entry in Training['saves']:
        Label, Source = Archives[state_of(Entry['save'])]
        if Source.name == Label and Source.is_absolute():
            Stamps.append((EvidenceStamp(Batches, Source), EvidenceStamp(Batches, Source.with_name('measurements.json'))))
    return Stamps


# a drained supervisor must revisit returns when any training dependency changes
def signal(cfg):
    """Wake on changes to current reports, returns, requests and training evidence."""
    chosen = settings(cfg)
    if chosen is None:
        return None

    def bounded(root, *parts):
        path = root.joinpath(*parts)
        try:
            if path.resolve() != path or not path.is_file():
                return None
            with path.open('rb') as stream:
                raw = stream.read(4 * 1024 * 1024 + 1)
            if len(raw) > 4 * 1024 * 1024:
                info = path.stat()
                return ('oversize', info.st_size, info.st_mtime_ns)
            return raw
        except (OSError, RuntimeError):
            return None

    def files(root, folder):
        directory = root / folder
        try:
            if directory.resolve() != directory:
                return [[folder, None]]
        except (OSError, RuntimeError):
            return [[folder, None]]
        rows = []
        for path in sorted(directory.glob('*.json')):
            raw = bounded(root, folder, path.name)
            rows.append([path.name, sha256(raw).hexdigest() if isinstance(raw, bytes) else raw])
        return rows

    queue = Path(chosen['queue']).resolve()
    registry = Path(chosen['registry']['output']).resolve()
    from ReaderStopWorker import NAMES
    Reservations = content(chosen['reserved'])
    Excluded = set(json.loads(Reservations))
    rows = files(registry, 'Experiments')
    returns = files(queue, 'Returned')
    dependencies = []
    for filename, _ in rows:
        name = Path(filename).stem
        if not re.fullmatch('[a-f0-9]{64}', name) or filename != name + '.json':
            continue
        active = bounded(queue, 'Requests', filename)
        stale = bounded(queue, 'Stale', filename)
        dependencies.append([name, sha256(active).hexdigest() if isinstance(active, bytes) else active,
                             sha256(stale).hexdigest() if isinstance(stale, bytes) else stale])
        raw = active if active is not None else stale
        report_raw = bounded(registry, 'Experiments', filename)
        if not isinstance(raw, bytes) or not isinstance(report_raw, bytes):
            continue
        try:
            request, report = json.loads(raw), json.loads(report_raw)
            if (request['id'] != name or digest({k: v for k, v in request.items() if k != 'id'}) != name
                    or report['request'] != name or report['state'] != 'captured'):
                continue
            for experiment in request['experiments']:
                recipe = experiment['recipe']
                if not isinstance(recipe, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._+-]{0,127}', recipe):
                    continue
                if recipe in Excluded or NAMES.search(recipe):
                    continue
                role = recipe + '-training'
                if role not in report['roles']:
                    continue
                path = registry / 'Captures' / ('experiment-' + name[:24]) / (role + '.json')
                try:
                    if path.resolve() != path or not path.is_file():
                        raise OSError('receipt is not a regular file in the capture folder')
                    stat = path.stat()
                    identity = (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
                    receipt, Locations = ReceiptInputs(str(path), identity, report['roles'][role].get('receipt_sha256'))
                    after = path.stat()
                    if (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns) != identity:
                        receipt = None
                except (OSError, RuntimeError):
                    receipt = None
                dependencies.append([name, role, receipt])
                if isinstance(receipt, str) and Locations:
                    dependencies.append(TrainingStamps(registry, recipe, experiment['training'], Locations))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return digest([rows, returns, sha256(Reservations).hexdigest(), dependencies, chosen.get("primitive_routes", {})])


def root_of(identity):
    return digest({k: v for k, v in identity.items() if k not in ('rerun', 'returned')})


# ---- explanations and design

@lru_cache(maxsize=8)
def insert_index(root, revision):
    # Use the registry's committed descriptors even when the worker checkout is older.
    result = subprocess.run(['git', '-C', root, 'show', revision + ':' + TOOLS +
                             '/Catalogue/Recipes/FeatureInsertRecipes.json'], capture_output=True)
    if result.returncode:
        return {}
    source = json.loads(result.stdout)
    require(source['schema_version'] == 1, 'unknown insert catalogue version')
    index = {}
    for entry in source['recipes']:
        index.setdefault(entry['type'], []).append(entry)
    return index


def insert_candidate(report, registry, selected):
    finding = report['finding']
    call = finding.get('existing_calls') or finding.get('draft') or {}
    if report.get('owner') != selected.get('owner') or selected['gap'] != report['gap']:
        return None
    kind = (selected.get('owner') or {}).get('native_type')
    if report.get('refused') or not kind or not call.get('owner') or not call.get('member') or call.get('documented_id') is None:
        return None
    entries = insert_index(registry['root'], registry['revision']).get(kind, [])
    if len(entries) != 1:
        return None
    entry = entries[0]
    if 'insert_sha256' in call and call['insert_sha256'] != digest(entry):
        return None
    if any(entry[key] != call[key] for key in ('owner', 'member')) or not entry['controls']:
        return None
    return dict(recipe=entry['id'], type=kind, owner=entry['owner'], member=entry['member'],
                definition=entry['definition'], documented_id=call['documented_id'])


def targets(report, row, assigned):
    require(report['gap'] == row['gap'] and report['decision'] == row['decision'],
            'decision report belongs to another gap or worker')
    kind, finding = report['decision'], report['finding']
    if kind not in ('incomplete_controls', 'missing_primitive'):
        return report, explanations(report)
    require(report['capture_authorized'] is False, 'decision cannot authorize captures')
    if kind == 'incomplete_controls':
        require(finding['recipe'] == row['recipe'], 'control report belongs to another recipe')
        controls = [finding]
        questions = ['do the missing controls reproduce the target with only the intended change?']
    else:
        controls = finding.get('controls', [])
        if not controls and report['status'] != 'resolved':
            assigned = row['recipe'] or assigned
            if not assigned:
                row.update(state='needs_builder', reason=report['summary'], capture_authorized=False)
                return None
            controls = [dict(recipe=assigned, status='no_program')]
        questions = ['does the target of the candidate recipe reproduce the missing record class?']
    lacking = [c for c in controls if c['status'] != 'complete']
    if not lacking:
        row.update(state='no_capture', reason=report['summary'])
        return None
    names = [c['recipe'] for c in lacking]
    require(all(map(valid_recipe, names)) and len(names) == len(set(names)), 'invalid or duplicate recipe')
    for control in lacking:
        require(control['status'] in ('request', 'held', 'no_program'), 'unknown control status')
        missing = control.get('missing', CONTRASTS)
        require(missing and set(missing) <= set(CONTRASTS), 'invalid missing controls')
    return dict(report, finding=dict(controls=lacking, candidates=names)), questions


def explanations(report):
    """List the fields that still explain the choice of recipe, or raise why no capture can tell them apart."""
    require(report['decision'] == 'design_decision', f"a {report['decision']} report names no competing explanations, so no capture can separate them")
    finding, reasons = report['finding'], []
    selector, controls = finding['selector'], finding.get('controls', [])
    if selector['kind'] is None and selector.get('without_readable_saves'):
        absent = selector['without_readable_saves']
        unreadable = sorted(c['recipe'] for c in controls if c['recipe'] in absent and c.get('retained_saves'))
        require(not unreadable, f"the reader cannot read the retained saves of {', '.join(unreadable)}, so more saves would not help")
        return [f"any field of the target record; no save of {', '.join(absent)} has been compared yet"]
    require(selector['kind'], 'no class or value differs between the retained saves of ' + '; '.join(' and '.join(pair) for pair in selector.get('unseparated', []))
            + ', so the reader must expose another field')
    contradicted = [row for row in selector.get('against', ()) if row['reason'] != 'fewer than two readable saves']
    if contradicted:
        reasons.append(f'{len(contradicted)} finding(s) in the retained saves already contradict the only explanation')
    fits = [list(selector['classes']), *selector.get('equally_good', ())] if selector['kind'] == 'class_presence' else []
    matched = [lead for lead in selector.get('integer_leads', ()) if lead['equals_readback']]
    if selector['kind'] == 'class_tag' and selector['reader_field'] is None:
        reasons.append(f"the reader names no field for the class tag {selector['offset_after_name']} bytes after the record name, and a capture cannot supply that name")
    if len(fits) < 2:
        foreign = sorted({json.dumps(row['value'], sort_keys=True) for row in finding.get('records', ()) if not row['recipes']})
        if foreign:
            reasons.append(f"live records hold {', '.join(foreign)}, which no candidate recipe writes, so a recipe that writes it is needed first")
    if controls and all(c['status'] == 'complete' for c in controls):
        reasons.append('every control is already retained and the explanations still agree with all of them')
    require(not reasons, '; '.join(reasons))
    if selector['kind'] == 'class_presence':
        return (['presence of ' + ', '.join(names) for names in fits]
                + [f"integer at {lead['offset']} bytes from the {lead['anchor']}, equal to {', '.join(lead['equals_readback'])}" for lead in matched])
    if selector['kind'] == 'class_tag':
        return [f"class tag {selector['offset_after_name']} bytes after the record name"]
    return [f"integer at {selector['offset']} bytes from the {selector['anchor']}"]


def selection_history(selection):
    """Use the exact exposure inventory and outstanding batches of this ranked selection."""
    history = selection.get('exposure')
    if not isinstance(history, dict) or history.get('status') != 'complete':
        return set(), (history.get('reason') if isinstance(history, dict) else None) or 'complete exposure history required'
    tokens = history.get('tokens')
    if (history.get('capture_authorized') is not False
            or any(not isinstance(history.get(key), str) or not re.fullmatch('[a-f0-9]{64}', history[key])
                   for key in ('baseline', 'snapshot_sha256'))
            or not isinstance(tokens, list) or not all(isinstance(t, str) and t and
                (not t.startswith('case:') or re.fullmatch(r'case:[0-9a-f]{64}', t)) for t in tokens)):
        return set(), 'malformed exposure history'
    if selection.get('batches') == {}:
        return {t for t in tokens if t.startswith('case:')}, None
    for folder in (HERE.parent, HERE.parents[4] / 'src'):
        if str(folder) not in sys.path:
            sys.path.append(str(folder))
    from GapExposure import _selection
    try:
        selected = _selection(selection)
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return set(), 'invalid selection controls: ' + str(error)[:240]
    return selected | {t for t in tokens if t.startswith('case:')}, None


def request_controls(request):
    for experiment in request['experiments']:
        for role in ('training', 'reserved'):
            yield experiment[role]


def compiled(chosen, recipes, excluded_tokens, prior, candidate):
    """Compile the candidate cases with the exact tools of the registry that would capture them."""
    registry = chosen['registry']
    result = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()), '--root', registry['root'], '--revision', registry['revision'],
                             '--registry-output', registry['output'], '--recipes', *recipes],
                            input=json.dumps(dict(tokens=sorted(excluded_tokens), candidate=candidate,
                                cases=[case for case in prior if case['recipe'] in recipes])),
                            env=dict(os.environ, PYTHONUTF8='1'), capture_output=True, text=True, encoding='utf-8', timeout=300)
    if result.returncode:
        raise OSError('the registry checkout could not compile the experiment: ' + result.stderr.strip()[-600:])
    return json.loads(result.stdout)


def design(chosen, report, open_, basis, excluded_tokens, prior, unsettled):
    """Choose the fewest cases that test every open explanation where a contrast is missing."""
    from ReaderStopWorker import NAMES
    excluded = set(json.loads(content(chosen['reserved'])))
    lacking = [c for c in report['finding']['controls'] if c['status'] != 'complete']
    held = sorted(c['recipe'] for c in lacking if c['recipe'] in excluded or NAMES.search(c['recipe']))
    require(not held, f"{', '.join(held)} is reserved")
    if (basis['root'], basis['report_sha256'], basis.get('primitive_route')) in unsettled:
        return None
    cases = compiled(chosen, [c['recipe'] for c in lacking], excluded_tokens, prior, basis.get('insert_candidate'))
    experiments, reasons = [], {}
    for control in lacking:
        recipe, case = control['recipe'], cases[control['recipe']]
        if 'error' in case:
            reasons.setdefault(case['error'], []).append(recipe)
            continue
        experiments.append(dict(case, recipe=recipe, missing=control.get('missing', list(CONTRASTS))))
        experiments[-1]['tests'] = len(open_) * len(experiments[-1]['missing'])
    require(not reasons, '; '.join(f"{', '.join(names)}: {reason}" for reason, names in sorted(reasons.items())))
    experiments.sort(key=lambda e: (-e['tests'] / len(e['training']['saves']), e['recipe']))
    leads = [name for name in open_ if name.startswith('integer')] if len(report['finding']['candidates']) < 3 else []
    body = dict(basis, schema_version=1, kind='gap-experiment', gap=report['gap'], explanations=open_, experiments=experiments,
                planned_captures=2 * len(experiments),
                leaves_open=[name + ': two recipes can contradict it but not prove it' for name in leads], accept=ACCEPT, falsify=FALSIFY,
                custody='reserved cases were frozen here before any capture; their results are never opened by this queue and never enter a roster',
                capture_authorized=False, native_acceptance='not_established')
    if report['decision'] in ('incomplete_controls', 'missing_primitive'):
        body['falsify'] = FALSIFY[:2] + ['the intended driving value does not follow the edit',
                                        'the target record class is absent from the returned saves']
    return dict(body, id=digest(body))


def cases_of(recipe, planned, excluded_tokens, prior, candidate=None):
    """Return the training and reserved case of one recipe, compiled and checked, in the registry checkout."""
    from CaptureTools.Catalogue.Recipes.RecipeRegistry import KRecipeBuilders
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    from CaseEvidence import ControlTokens
    from RegistryQualification import Digest, Value

    def checked(case):
        full = ValidateSolid(case)
        program = full.get('options', {}).get('program')
        require(program, 'the registry compiles no recipe program for it')
        if candidate:
            operation = program['operation']
            require(recipe == candidate['recipe'] and operation.get('kind') == 'feature_insert'
                    and all(operation.get(k) == candidate[k] for k in ('owner', 'member', 'type', 'definition')),
                    'the compiled insert does not match the typed primitive')
        target = program['operation'].get('feature_name') or 'RecipeFeature'
        saves = [{'save': name, 'use': 'repeat', 'change': None} for name in ('baseline-a', 'baseline-b')]
        for edit in program['edits']:
            changed = sorted(k for k in full['parameters'].keys() | edit['parameters'].keys() if full['parameters'].get(k) != edit['parameters'].get(k))
            require(changed == [edit['parameter']], f"the edit of {edit['parameter']} changes {', '.join(changed) or 'nothing'}, not one input")
            owned = program['bindings'].get(edit['parameter'], {}).get('owner') == target
            saves.append({'save': f"edit-{edit['parameter']}-{edit['value']}", 'use': 'driving_edit' if owned else 'edit_of_another_feature',
                          'change': {'parameter': edit['parameter'], 'from': full['parameters'].get(edit['parameter']), 'to': edit['value']}})
        for variant in program['variants']:
            options = {k: v for k, v in full['options'].items() if k != 'program'}
            changed = [k for k in options.keys() | variant['options'].keys() if options.get(k) != variant['options'].get(k)]
            require(variant['parameters'] == full['parameters'] and len(changed) == 1, f"the variant {variant['name']} does not change exactly one input")
            saves.append({'save': variant['name'], 'use': 'negative_control' if variant['name'] == 'units-inch' else 'variant',
                          'change': {'variant': variant['name']}})
        uses = [row['use'] for row in saves]
        require('driving_edit' in uses, f'the program has no edit that drives {target}')
        require('negative_control' in uses, 'the program has no inch save as negative control')
        return {'case': case, 'case_sha256': Digest(full), 'saves': saves}

    builder = KRecipeBuilders.get(recipe)
    require(builder is not None and 'solidworks' in builder.get('applications', ('solidworks',)), 'the registry cannot author this recipe')
    require(builder.get('domains'), 'the recipe has no parameter domain, so no independent case can be reserved')
    seen = set(excluded_tokens)
    for case in [*planned.get('cases', {}).values(), *prior]:
        if case['recipe'] == recipe:
            seen.update(ControlTokens(case))

    def candidates():
        yield {'recipe': recipe, 'parameters': {}}
        # The registry plans its own cases with seeds below 256.
        for seed in range(256, 512):
            yield {'recipe': recipe, 'parameters': {n: Value(builder, n, seed, 0, i)
                      for i, n in enumerate(sorted(builder['domains']))}}

    pair = {}
    for case in candidates():
        try:
            tokens = ControlTokens(case)
        except ValueError:
            continue
        if not tokens.isdisjoint(seen):
            continue
        role = 'reserved' if pair else 'training'
        pair[role] = dict(checked(case), tokens=sorted(tokens))
        seen.update(tokens)
        if role == 'reserved':
            return pair
    raise Refused('no unexposed training and reserved pair remains in the parameter domain')


# ---- results

def state_of(save):
    """Compare an edit by its number, because SOLIDWORKS programs write 14 where Python writes 14.0."""
    edit = re.fullmatch(r'edit-(\w+)-(.+)', save)
    return (edit[1], float(edit[2])) if edit else save


def roster(request, status, registry):
    """Verify every returned training file and list it for the decision worker. The reserved results are only hashed."""
    folder = registry / 'Captures' / ('experiment-' + request['id'][:24])
    rows, builds, held = [], set(), {}
    for experiment in request['experiments']:
        recipe = experiment['recipe']
        for part in ('training', 'reserved'):
            role = recipe + '-' + part
            told = status['roles'].get(role)
            require(told is not None, f'the registry returned no {role} result')
            require(told['outcome'] == 'reported', f'the registry rejected {role}')
            require(told['case_sha256'] == experiment[part]['case_sha256'], f'{role} was captured from another case')
            raw = pinned(folder / (role + '.json'), told['receipt_sha256'])
            if part == 'reserved':
                continue
            receipt = json.loads(raw)
            require(sha256(json.dumps(receipt['case'], sort_keys=True, allow_nan=False).encode()).hexdigest() == experiment[part]['case_sha256'],
                    f'{role} holds another case')
            require(receipt['capture_tools'] == request['capture_tools'], f'{role} was captured with other tools')
            measured, pin = receipt['measurements'], receipt['receipt']['measurement_receipt_sha256']
            require(not measured['errors'] and not receipt['receipt']['errors'], f'{role} reports capture errors')
            builds.add(measured['exact_application_build'])
            files = {state_of(Path(a['file']).stem.removeprefix(recipe + '-solidworks-')): a for a in receipt['archives']}
            missing = [save['save'] for save in experiment[part]['saves'] if state_of(save['save']) not in files]
            require(len(files) == len(receipt['archives']) and not missing, f"{role} is partial; it lacks {', '.join(missing) or 'distinct file names'}")
            for save in experiment[part]['saves']:
                archive = files[state_of(save['save'])]
                name, path = archive['file'], Path(archive['path'])
                require(path.is_absolute() and path.name == name and path.resolve(strict=True).is_relative_to(registry.resolve() / 'Batches'),
                        f'{name} lies outside the registry batches')
                require(not archive['save_errors'] and not archive['save_warnings'], f'{name} was saved with errors or warnings')
                require(archive['sha256'] not in held, f"{name} has the same bytes as {held.get(archive['sha256'])}")
                held[archive['sha256']] = name
                pinned(path, archive['sha256'])
                pinned(path.with_name('measurements.json'), pin)
                rows.append({'recipe': recipe, 'role': 'training', 'scope': 'training_audit', 'file': str(path), 'sha256': archive['sha256'],
                             'bytes': archive['size_bytes'], 'measurement': pin, 'capture': request['id'], 'id': role + ':' + save['save']})
    require(len(builds) == 1, 'the saves come from different application builds: ' + ', '.join(sorted(map(str, builds))))
    return rows


def tools_of(chosen):
    return subprocess.run(['git', '-C', chosen['registry']['root'], 'rev-parse', chosen['registry']['revision'] + ':' + TOOLS],
                          capture_output=True, text=True, check=True).stdout.strip()


def pins_of(chosen):
    return {'capture_tools': tools_of(chosen), 'designer_sha256': sha256(content(__file__)).hexdigest(), 'reserved_sha256': sha256(content(chosen['reserved'])).hexdigest()}


def training_return(request, rows):
    return {'root': request['root'], 'gap': request['gap'], 'request': request['id'],
            'capture_tools': request['capture_tools'], 'training_only': True, 'qualification': False, 'roster': rows}


def collect(cfg):
    """Turn verified registry results into a training roster for the exact gap state that asked for them."""
    from GapProgress import atomic
    chosen, outcomes = settings(cfg), {}
    if chosen is None:
        return outcomes
    queue, registry = Path(chosen['queue']), Path(chosen['registry']['output'])
    back, pins = returned(cfg), pins_of(chosen)
    for name, request in records(queue / 'Requests').items():
        path = registry / 'Experiments' / (name + '.json')
        if request['root'] in back and json.loads(pinned(*back[request['root']]))['request'] == name:
            outcomes[name] = 'returned', 'the verified training saves are part of the gap record'
            continue
        if not route_matches(request, chosen) or any(request[k] != v for k, v in pins.items()):
            continue
        if not path.is_file():
            outcomes[name] = 'queued', 'the registry has not reported on this request'
            continue
        raw = content(path)
        try:
            status = json.loads(raw)
            if status['state'] != 'captured':
                outcomes[name] = ('queued' if status['state'] == 'pending' else 'result_refused'), 'registry: ' + status['reason']
                continue
            require(status['request'] == name, 'the registry report belongs to another request')
            require(status['capture_tools'] == request['capture_tools'], 'registry reports other capture tools')
            rows = roster(request, status, registry)
        except (ValueError, KeyError, TypeError, AttributeError, FileNotFoundError) as error:
            outcomes[name] = 'result_refused', (str(error) if isinstance(error, (Refused, FileNotFoundError)) else 'malformed registry result: ' + repr(error))[:600]
            continue
        (queue / 'Returned').mkdir(parents=True, exist_ok=True)
        atomic(queue / 'Returned' / (request['root'][:24] + '.json'),
               training_return(request, rows))
        outcomes[name] = 'returned', 'the verified training saves are part of the gap record'
    return outcomes


# ---- one step after each wake

def advance(config_path, report, outcomes, checkpoint=None):
    """Bring the requests in line with the gaps that wait now, and publish why each gap has a request or none."""
    from GapProgress import atomic, inputs
    cfg, paths, items, source_pins, _ = inputs(config_path)
    chosen = settings(cfg)
    if chosen is None:
        return None
    queue, registry = Path(chosen['queue']), Path(chosen['registry']['output'])
    (queue / 'Requests').mkdir(parents=True, exist_ok=True)
    try:
        previous = {row['root']: row for row in json.loads(content(queue / 'Queue.json'))['gaps']}
    except (FileNotFoundError, json.JSONDecodeError):
        previous = {}
    pins = pins_of(chosen)
    selection = json.loads(pinned(paths['selection'], source_pins['selection']))
    exposure, hold = selection_history(selection)
    requests, waiting = records(queue / 'Requests'), {row['id']: row for row in report['blocked'] if row['state'] == 'waiting_evidence'}
    waiting.update({entry['id']: entry for entry in report.get('experiment_reports', [])})
    keep, rows, fresh = set(), [], []
    for item in items:
        root, entry = root_of(item['identity']), waiting.get(item['id'])
        own = [name for name, r in requests.items() if r['root'] == root]
        row = {'gap': item['gap'], 'root': root, 'decision': item['decision'], 'request': None}
        if item['decision'] in ('missing_primitive', 'incomplete_controls'):
            row['recipe'] = item['recipe']
        if item['identity'].get('returned'):
            keep.update(own)
            rows.append(dict(row, state='returned', request=own[0] if own else None, reason='the gap was given its captures' if entry is None or entry['state'] == 'completed' else
                             'the returned captures did not settle the gap, and one gap state gets one experiment: ' + entry.get('reason', 'no evidence attached')[:600]))
            continue
        if hold and (entry is not None or own):
            rows.append(dict(row, state='exposure_held', reason=hold))
            continue
        if any(not exposure.isdisjoint(control.get('tokens', []))
               for name in own for control in request_controls(requests[name])):
            rows.append(dict(row, state='exposure_held', reason='queued controls overlap the current exposure inventory'))
            continue
        if entry is None:
            # The attempt has not finished, so nothing says that its evidence changed.
            keep.update(name for name in own if route_matches(requests[name], chosen)
                        and all(requests[name][k] == v for k, v in pins.items()))
            continue
        path = next((e for e in entry.get('evidence', ()) if Path(e['path']).name == 'Decision.json'), None)
        if path is None:
            rows.append(dict(row, state='refused', reason='the gap has no decision report that names what to capture: ' + entry.get('reason', 'no evidence attached')[:600]))
            continue
        basis = dict(pins, root=root, report_sha256=path['sha256'], reader_revision=item['pins']['reader_revision'], rule_sha256=item['identity']['rule_sha256'])
        if item['decision'] in ('missing_primitive', 'incomplete_controls'):
            row['report'] = path
            if item['decision'] == 'missing_primitive' and not item['recipe']:
                try:
                    decision = json.loads(pinned(path['path'], path['sha256']))
                    if not decision['finding'].get('controls') and decision['status'] != 'resolved':
                        assigned = route(chosen, root)
                        candidate = insert_candidate(decision, chosen['registry'], selection['decisions'][item['rank']])
                        if candidate and assigned in (None, candidate['recipe']):
                            basis['insert_candidate'] = row['insert_candidate'] = candidate
                            assigned = None
                        basis['primitive_route'] = assigned
                except (KeyError, TypeError, AttributeError, ValueError, FileNotFoundError) as error:
                    rows.append(dict(row, state='refused', reason='invalid primitive evidence: ' + str(error)[:600]))
                    continue
        row['basis'] = digest(basis)
        current = next((name for name in own if all(k in requests[name] and requests[name][k] == v for k, v in basis.items())), None)
        if current:
            keep.add(current)
            state, reason = outcomes.get(current, ('queued', 'the registry has not reported on this request'))
            rows.append(dict(row, request=current, state=state, reason=reason))
        elif (previous.get(root, {}).get('basis') == row['basis'] and previous[root]['state'] == 'refused'
              and previous[root].get('selection_sha256') == source_pins['selection']):
            rows.append(previous[root])
        else:
            rows.append(row)
            fresh.append((row, path, basis))
    for name in sorted(requests.keys() - keep):
        (queue / 'Stale').mkdir(exist_ok=True)
        move(queue / 'Requests' / (name + '.json'), queue / 'Stale' / (name + '.json'))
    # A withdrawn request can still be running, so it keeps its full budget until the registry reports what it was charged.
    prior = [control['case'] for name in sorted(keep) for control in request_controls(requests[name])]
    for name in keep:
        for control in request_controls(requests[name]):
            exposure.update(control.get('tokens', []))
    used = sum(requests[name]['planned_captures'] for name in keep)
    unsettled, released = set(), {}
    for name, request in records(queue / 'Stale').items():
        if name in keep:
            continue
        path = registry / 'Experiments' / (name + '.json')
        planned = request['planned_captures']
        try:
            told = json.loads(content(path))
        except (OSError, ValueError, UnicodeError):
            told = None
        charged = told.get('charged') if isinstance(told, dict) else None
        valid = (isinstance(told, dict) and told.get('state') == 'withdrawn' and told.get('request') == name
                 and type(charged) is int and 0 <= charged <= planned)
        used += charged if valid else planned
        if valid and not charged:
            released.setdefault(request['root'], []).append(name)
        else:
            unsettled.add((request['root'], request['report_sha256'], request.get('primitive_route')))
            for control in request_controls(request):
                prior.append(control['case'])
                exposure.update(control.get('tokens', []))
    for row, evidence, basis in fresh:
        left, known = chosen['capture_budget'] - used, previous.get(row['root'], {})
        if known.get('basis') == row['basis'] and known.get('planned', 0) > left:
            row.update({k: known[k] for k in ('state', 'planned')}, reason=short(known['planned'], left, chosen))
            continue
        try:
            decision = json.loads(pinned(evidence['path'], evidence['sha256']))
            plan = targets(decision, row, basis.get('primitive_route') or basis.get('insert_candidate', {}).get('recipe'))
            if plan is None:
                continue
            issuance = dict(basis, selection_sha256=source_pins['selection'])
            if row['root'] in released:
                issuance['withdrawals_sha256'] = digest(sorted(released[row['root']]))
            request = design(chosen, *plan, issuance, exposure, prior, unsettled)
            if request is None:
                row.update(state='withdrawal_held', reason='the previous request may have spent charges for this decision')
                continue
        except (Refused, KeyError, TypeError, AttributeError, json.JSONDecodeError, FileNotFoundError) as error:
            row.update(state='refused', selection_sha256=source_pins['selection'], reason=str(error) if isinstance(error, Refused) else 'malformed decision report: ' + repr(error))
            continue
        if request['planned_captures'] > left:
            row.update(state='over_budget', planned=request['planned_captures'], reason=short(request['planned_captures'], left, chosen))
            continue
        if checkpoint:
            checkpoint('design')
        pinned(config_path, source_pins['config'])
        pinned(paths['selection'], source_pins['selection'])
        pinned(paths['ranking'], source_pins['ranking'])
        pinned(chosen['reserved'], pins['reserved_sha256'])
        atomic(queue / 'Requests' / (request['id'] + '.json'), request)
        prior.extend(control['case'] for control in request_controls(request))
        if checkpoint:
            checkpoint('request')
        used += request['planned_captures']
        row.update(request=request['id'], state='queued', reason='the registry has not reported on this request')
    atomic(queue / 'Queue.json', {'schema_version': 1, 'capture_budget': chosen['capture_budget'], 'captures_planned': used, 'gaps': rows,
                                  'capture_authorized': False, 'native_acceptance': 'not_established'})
    return rows


def short(planned, left, chosen):
    return f"the experiment needs {planned} captures and {max(left, 0)} of {chosen['capture_budget']} are left"


def move(source, target):
    for attempt in range(20):
        try:
            return os.replace(source, target)
        except PermissionError:
            if attempt == 19:
                raise
            time.sleep(.05)


def main():
    parser = argparse.ArgumentParser(description='Compile candidate experiments with one pinned registry checkout.', allow_abbrev=False)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--registry-output', type=Path, required=True)
    parser.add_argument('--recipes', nargs='+', required=True)
    args = parser.parse_args()
    automation = args.root.resolve(strict=True) / 're/automation'
    sys.path[:0] = [str(p) for p in (automation, args.root / 'src', automation / 'InferenceGrid/Authoring', automation / 'InferenceGrid/Authoring/Independent')]
    sys.modules.pop('Records')
    from RegistryQualification import Clean
    Clean(args.root, args.revision)
    try:
        history = json.load(sys.stdin)
    except ValueError:
        parser.error('the queue must supply the pinned exclusion inventory on stdin')
    result = {}
    for recipe in args.recipes:
        plan = args.registry_output / 'Plans' / (recipe + '.json')
        try:
            result[recipe] = cases_of(recipe, json.loads(content(plan)) if plan.is_file() else {}, history['tokens'], history['cases'], history.get('candidate'))
        except ValueError as error:
            result[recipe] = {'error': str(error)}
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
