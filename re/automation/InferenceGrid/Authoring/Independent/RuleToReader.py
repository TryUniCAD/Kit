# SPDX-License-Identifier: MIT
"""Turn one proven read rule into a checked reader patch for review. It never commits, pushes, merges or deploys."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1]), str(HERE.parents[2])]
import RepairReader
from DirectionCaptureRequests import FORBIDDEN
from GapKnowledge import Store
from GapProgress import atomic
from NativeAcceptance.CompareDocument import SameValues
from RepairVerification import Git, Lock, ReaderAllowed, Sha, Stage
from RuleContract import load, pinned_bytes, reader_check, require
from RuleGate import agrees
from RuleObserve import observe
from RunRuleReplay import bound, neutral, owner, still
from SourceConditions import mismatch, survey

HOLDS = HERE / 'ReaderRules/Holds.json'
READER = 'src/convert/adapters/solidworks'
DIGEST = 'solidworks_source_semantic_sha256'
# Where the reader keeps each structured condition of a rule, once a patch makes an operation carry it.
CARRIED = {'container_version': 'source_container_version', 'generation': 'source_generation', 'native_class': 'source_class'}
# Match the restriction in existing knowledge records before using its reviewed typed paths.
RESTRICTIONS = 'single join, ordinary midplane end and complete typed owner graph'
SCOPE = 'Core/TypedResolved/ReadMidplaneScope.py'
IMPORT = '''from convert.adapters.solidworks.Core.TypedResolved.ReadMidplaneScope import (
    ReadMidplaneScope,
)
'''
CARRY = '''    ClassNames = {{Feature.object_id: Feature.class_name for Feature in Model.features}}
    Scopes = {{
        Operation.object_id: ReadMidplaneScope(Archive, Model, Operation)
        for Operation in Model.operations
    }}
    Joins = sum(Operation.kind == {join_kind} for Operation in Model.operations)
    Model = Replace(
        Model,
        operations=tuple(
            Replace(
                Operation,
                source_container_version=Archive.format_version,
                source_generation=ContainerMo(Archive.streams),
                source_class=ClassNames.get(Operation.object_id, ""),
                source_joins=Joins,
                source_owner_graph=Scopes[Operation.object_id][0],
                source_midplane_end=Scopes[Operation.object_id][1],
            )
            for Operation in Model.operations
        ),
    )
'''
FIELDS = '''    source_container_version: int | None = None
    source_generation: int | None = None
    source_class: str = ""
    source_joins: int = 0
    source_owner_graph: bool = False
    source_midplane_end: bool = False
'''
CODES = ('family_code', 'operation_code', 'schema_code')
FILES = {'Change.patch', 'Receipt.json'}
SPARE = 4 * 1024**3


def pause(stage):
    marker = os.environ.get('RULE_TO_READER_TEST_' + stage)
    if marker:
        Path(marker).write_text('ready')
        while Path(marker).exists():
            time.sleep(.05)


def hold_children():
    """Put this process in a job, so a kill also ends its readers and leaves no process that holds the work folder."""
    import win32api
    import win32job
    job = win32job.CreateJobObject(None, '')
    limits = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
    limits['BasicLimitInformation']['LimitFlags'] = win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, limits)
    win32job.AssignProcessToJobObject(job, win32api.GetCurrentProcess())
    # Closing the handle would end this process too, so only its exit may close it.
    job.Detach()


def remove(folder):
    # Git marks its objects read-only, which stops a plain delete on Windows.
    def writable(function, path, error):
        os.chmod(path, stat.S_IWRITE)
        function(path)
    if folder.exists():
        shutil.rmtree(folder, onexc=writable)


def withdraw(folder):
    """Remove an earlier patch, but never a folder that holds anything else."""
    if folder.exists():
        require({p.name for p in folder.iterdir()} <= FILES, 'patch folder holds other files: ' + str(folder))
        shutil.rmtree(folder)


def checkout(repo, folder, revision):
    """A separate repository that borrows the objects, so nothing is written to the reader's own repository."""
    folder.mkdir(parents=True)
    Git(folder, 'init', '--quiet')
    common = Git(repo, 'rev-parse', '--path-format=absolute', '--git-common-dir').stdout.strip()
    (folder / '.git/objects/info/alternates').write_text(common + '/objects\n', encoding='utf-8', newline='\n')
    for key, value in {'core.autocrlf': 'false', 'core.longpaths': 'true', 'core.abbrev': '40', 'diff.noprefix': 'false', 'diff.mnemonicPrefix': 'false',
                       'diff.algorithm': 'myers', 'diff.context': '3', 'diff.indentHeuristic': 'true'}.items():
        Git(folder, 'config', key, value)
    Git(folder, 'sparse-checkout', 'set', '--cone', '--', 'src')
    Git(folder, 'checkout', '--quiet', '--detach', revision)
    return folder


def freeze(registry, target, reserved, recipes):
    """Copy the retained captures without opening a reserved one. A recipe that needs a reserved file is left out whole."""
    def closed(*names):
        return any(FORBIDDEN.search(n) or part in reserved for n in names for part in Path(n).parts)
    files, kept, left = {}, [], []
    listed = load((registry / 'Files.json').read_bytes())
    for plan in sorted((registry / 'Plans').glob('*.json')):
        recipe = plan.stem
        if recipes and recipe not in recipes:
            continue
        if closed(recipe):
            left.append(recipe)
            continue
        captures = {p: load(p.read_bytes()) for p in sorted((registry / 'Captures' / recipe).glob('*.json'))}
        archives = [a for receipt in captures.values() for a in receipt.get('archives', [])]
        if closed(*(str(Path(a['path']).relative_to(registry)) for a in archives)):
            left.append(recipe)
            continue
        kept.append(recipe)
        (target / 'Plans').mkdir(parents=True, exist_ok=True)
        shutil.copyfile(plan, target / 'Plans' / plan.name)
        for path, receipt in captures.items():
            for archive in receipt.get('archives', []):
                name = Path(archive['path']).relative_to(registry)
                files[name.as_posix()] = archive['sha256']
                archive['path'] = str(target / name)
            copy = target / path.relative_to(registry)
            copy.parent.mkdir(parents=True, exist_ok=True)
            atomic(copy, receipt)
    require(not recipes or not recipes - set(kept) - set(left), 'registry lacks a requested recipe')
    files.update({p: h for p, h in listed.items() if Path(p).parts[-2] in kept and not closed(p)})
    require(files, 'registry holds no usable native file')
    for name, pin in files.items():
        raw = (registry / name).read_bytes()
        require(sha256(raw).hexdigest() == pin, 'registry file changed: ' + name)
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        (target / name).write_bytes(raw)
    atomic(target / 'Files.json', files)
    return files, kept, left


def originals(rule, fields, folder):
    """The measured values of every original on which the rule was proven."""
    found = {}
    for ref in rule['evaluations']:
        evaluation = load(pinned_bytes(ref['path'], ref['sha256'], ROOT))
        if evaluation['role'] == 'negative':
            continue
        for row in evaluation['rows']:
            if row['field'] not in fields:
                continue
            pin = row['source_sha256']
            if pin not in found:
                require(not FORBIDDEN.search(row['source_path']), 'evidence names a reserved source')
                path = folder / (pin + '.SLDPRT')
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(pinned_bytes(row['source_path'], pin, ROOT))
                found[pin] = dict(path=path, fields={})
            found[pin]['fields'][row['field']] = row['measured']
    require(found and all(set(v['fields']) == set(fields) for v in found.values()), 'proven originals do not cover every field')
    return dict(sorted(found.items()))


def read(reader, sources, target, name, keep=None):
    """Read parts in a fresh process. The first read of a checkout also fills the bytecode cache of later ones."""
    if keep:
        keep.mkdir()
    request = target.with_suffix('.Request.json')
    atomic(request, dict(reader=str(reader), sources=sources, target=name, keep=str(keep) if keep else None))
    run = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--read-parts', str(request), str(target)], capture_output=True, text=True)
    require(run.returncode == 0, 'reader process failed: ' + run.stderr.strip()[-600:])
    return load(target.read_bytes())


def read_parts(request, target):
    request = load(request.read_bytes())
    sys.path.insert(0, str(Path(request['reader']) / 'src'))
    from convert import open_document
    import convert.adapters.solidworks as adapter
    require(Path(adapter.__file__).resolve().is_relative_to(Path(request['reader']).resolve()), 'another reader was imported')
    result = {}
    def mask(value, path, native, found):
        if isinstance(value, list):
            for index, item in enumerate(value):
                mask(item, f'{path}/{index}', native, found)
        elif isinstance(value, dict):
            native = (value.get('attributes') or {}).get('native_object_id', native) if isinstance(value.get('attributes'), dict) else native
            for key, item in value.items():
                if key == request['target']:
                    found[path + '/' + key] = [native, item]
                    value[key] = None
                else:
                    mask(item, path + '/' + key, native, found)
    for pin, path in request['sources'].items():
        raw = Path(path).read_bytes()
        require(sha256(raw).hexdigest() == pin, 'part changed: ' + path)
        try:
            document = json.loads(open_document(raw, source_format='solidworks' + Path(path).suffix.lower(), strict=True,
                                                include_brep=False, include_tessellation=False).to_json(indent=None))
        except (ValueError, KeyError, OSError, TypeError, IndexError, AttributeError) as error:
            result[pin] = dict(error=[type(error).__name__, str(error)])
            continue
        if request['keep']:
            atomic(Path(request['keep']) / (pin + '.json'), document)
        found = {}
        # The reader stores a hash of the whole document, so this one value must follow every other.
        digest = document['metadata'].pop(DIGEST)
        mask(document, '', None, found)
        result[pin] = dict(values=found, digest=digest, rest=sha256(json.dumps(document, sort_keys=True).encode()).hexdigest())
    atomic(target, result)


def unread(value):
    value = value.get('value') if isinstance(value, dict) else value
    return value is None or isinstance(value, str) and value.startswith('native:')


def branches(value):
    """The codes a conditional chain already maps, its carrier, and the fallback that reports an unread code."""
    mapped, carrier = {}, None
    while isinstance(value, ast.IfExp):
        tests = value.test.values if isinstance(value.test, ast.BoolOp) and isinstance(value.test.op, ast.And) else [value.test]
        test = tests[-1]
        if not (isinstance(test, ast.Compare) and isinstance(test.left, ast.Attribute) and isinstance(test.left.value, ast.Name)
                and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq) and isinstance(test.comparators[0], ast.Constant)
                and type(test.comparators[0].value) is int and carrier in (None, ast.unparse(test.left))):
            return None
        carrier = ast.unparse(test.left)
        mapped[test.comparators[0].value] = value.body
        value = value.orelse
    if not (mapped and isinstance(value, ast.JoinedStr) and len(value.values) == 2 and isinstance(value.values[0], ast.Constant)
            and value.values[0].value == 'native:' and isinstance(value.values[1], ast.FormattedValue) and ast.unparse(value.values[1].value) == carrier):
        return None
    return mapped, carrier, value


def sites(root, name):
    """Every place where the reader fills this neutral name from a native code it still carries."""
    for path in sorted((root / READER).rglob('*.py')):
        relative = path.relative_to(root).as_posix()
        text = path.read_text(encoding='utf-8')
        if not ReaderAllowed(relative) or name not in text:
            continue
        for node in ast.walk(ast.parse(text)):
            values = ([k.value for k in node.keywords if k.arg == name] if isinstance(node, ast.Call) else
                      [v for k, v in zip(node.keys, node.values) if isinstance(k, ast.Constant) and k.value == name] if isinstance(node, ast.Dict) else [])
            for value in values:
                if chain := branches(value):
                    yield path, relative, *chain


def written(sample, value):
    """Write the value in the form its neighbours have: an enum member or its wire text."""
    if isinstance(sample, ast.Attribute):
        return ast.unparse(sample.value) + '.' + value.upper()
    require(isinstance(sample, ast.Constant) and isinstance(sample.value, str), 'unsupported value form beside the new code')
    return json.dumps(value)


def guard(variable, codes):
    return [f'{variable}.{name}' if allowed[0] is True else f'{variable}.{name} == {json.dumps(allowed[0])}' if len(allowed) == 1 else
            f"{variable}.{name} in ({', '.join(map(json.dumps, allowed))})"
            for name, allowed in codes.items()]


def insert(root, name, values, codes):
    """Add each proven code before the fallback. Codes that the reader maps already must agree with the rule."""
    edits, places = {}, []
    for path, relative, mapped, carrier, fallback in sites(root, name):
        sample = next(iter(mapped.values()))
        missing = {}
        for code, value in values.items():
            if code not in mapped:
                missing[code] = written(sample, value)
            else:
                require(ast.unparse(mapped[code]) == ast.unparse(ast.parse(written(sample, value), mode='eval')), f'{relative} maps code {code} to another value')
        if missing:
            edits.setdefault(path, []).append((fallback, carrier, missing))
            places.append(dict(file=relative, line=fallback.lineno, carrier=carrier, codes=sorted(missing)))
    for path, rows in edits.items():
        lines = path.read_bytes().split(b'\n')
        for fallback, carrier, missing in sorted(rows, key=lambda r: -r[0].lineno):
            line = lines[fallback.lineno - 1]
            head, body, tail = line[:fallback.col_offset], line[fallback.col_offset:fallback.end_col_offset], line[fallback.end_col_offset:]
            require(fallback.lineno == fallback.end_lineno and head.strip() == b'else', 'unsupported layout of the fallback')
            outer = len(head) - len(head.lstrip())
            block = []
            for depth, (code, value) in enumerate(sorted(missing.items())):
                space = ' ' * (outer + 4 * depth + 4)
                tests = guard(carrier.rsplit('.', 1)[0], codes) + [f'{carrier} == {code}']
                joined = space + 'if ' + ' and '.join(tests)
                block += [space + value] + ([joined] if len(joined) <= 88 else
                          [space + 'if (', space + '    ' + tests[0], *(space + '    and ' + t for t in tests[1:]), space + ')'])
                block.append(space + 'else ' + ('(' if depth < len(missing) - 1 else body.decode()))
            block += [' ' * (outer + 4 * depth) + ')' for depth in range(len(missing) - 1, 0, -1)]
            lines[fallback.lineno - 1:fallback.lineno] = [head + b'(', *(b.encode() for b in block), b' ' * outer + b')' + tail]
        path.write_bytes(b'\n'.join(lines))
    return places


# the generator needs the reviewed selectors before any reader or part is opened
def source_paths(scope):
    (value,) = (node.value for node in ast.parse(scope).body if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == 'KMidplaneSourcePaths' for target in node.targets))
    require(isinstance(value, ast.Call) and isinstance(value.func, ast.Name)
            and value.func.id == 'MidplaneSourcePaths' and not value.args, 'invalid midplane source paths')
    types = dict.fromkeys(('join_kind', 'owner_class', 'profile_class', 'end_field', 'end_class', 'end_mode_field',
                           'depth_field', 'depth_value_field'), str) | dict.fromkeys(('join_count', 'end_mode'), int)
    require(len(value.keywords) == len(types) and {keyword.arg for keyword in value.keywords} == types.keys(),
            'invalid midplane source path fields')
    paths = {keyword.arg: ast.literal_eval(keyword.value) for keyword in value.keywords}
    require(all(type(paths[key]) is kind for key, kind in types.items()), 'invalid midplane source path types')
    require(paths['join_kind'] == 'join' and paths['join_count'] == 1, 'source paths must describe the proven single join')
    return paths


def carry(root, wanted, paths):
    """Carry the reviewed archive, class, join and typed scope conditions on each decoded operation."""
    places = []
    scope = root / READER / SCOPE
    require(not scope.exists() or scope.read_bytes().replace(b'\r\n', b'\n') == wanted.replace(b'\r\n', b'\n'), SCOPE + ' exists in another form')
    if not scope.exists():
        scope.write_bytes(wanted)
        places.append(dict(file=scope.relative_to(root).as_posix(), line=1, carrier='source conditions', codes=[]))
    carry_text = CARRY.format(join_kind=json.dumps(paths['join_kind']))
    for relative, kind, name, text in (
        (READER + '/Core/Native.py', ast.ClassDef, 'NativeOperation', FIELDS),
        (READER + '/Core/Adapter.py', ast.FunctionDef, 'NativePartModel', carry_text),
    ):
        path = root / relative
        source = path.read_bytes().decode()
        if text in source:
            continue
        require('source_generation' not in source, relative + ' carries the source conditions in another form')
        tree = ast.parse(source)
        owner, = (n for n in tree.body if isinstance(n, kind) and n.name == name)
        after = [n for n in owner.body if isinstance(n, ast.AnnAssign)][-1:] if kind is ast.ClassDef else [
            n for n in owner.body if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == 'Model' and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == 'DecodeNativeModel']
        require(len(after) == 1, relative + ' has no single place to carry the source conditions')
        lines = source.split('\n')
        first = None
        if kind is ast.FunctionDef:
            first = next((n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == 'convert.adapters.solidworks.Core.TypedResolved.WithTypedNative'), None)
            require(first is not None, relative + ' has no place for the scope import')
        lines[after[0].end_lineno:after[0].end_lineno] = text.rstrip('\n').split('\n')
        if first is not None:
            lines[first.lineno - 1:first.lineno - 1] = IMPORT.rstrip('\n').split('\n')
        path.write_bytes('\n'.join(lines).encode())
        places.append(dict(file=relative, line=after[0].end_lineno, carrier='source conditions', codes=[]))
    return places


def outside(before, after, wanted, rule, base, paths):
    """Only the rule's own values may change, only where the reader had none, and only on parts the rule covers."""
    changed = {}
    require(before.keys() == after.keys(), 'reader replay changed the part roster')
    for pin, old in before.items():
        new = after[pin]
        if 'error' in old or 'error' in new:
            require(old == new, 'the patch changes how a part stops: ' + pin)
            continue
        require(old['rest'] == new['rest'] and old['values'].keys() == new['values'].keys() and (old['digest'] == new['digest'] or old['values'] != new['values']),
                'the patch changes another value of part ' + pin)
        for path, (native, value) in old['values'].items():
            if value != new['values'][path][1]:
                require(unread(value) and any(new['values'][path][1] in (w, w['value']) for w in wanted), 'the patch replaces a value it does not own in part ' + pin)
                changed.setdefault(pin, set()).add(native)
    parts = survey(str(base), [[str(paths[pin]), pin] for pin in changed])
    for (pin, natives), part in zip(changed.items(), parts, strict=True):
        for native in natives:
            why = mismatch(rule['conditions'], part, native)
            require(why is None, f'the patch reaches part {pin} outside the proven conditions: {why}')
    return sorted(changed)


def spare():
    from WindowsResources import host_resources
    require(host_resources()['available_memory_bytes'] >= SPARE, 'less than 4 GiB of memory is free')


def both(workers, function, *rows):
    spare()
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(lambda row: function(*row), rows))


def build(args, rule, binding, work, scope, paths):
    """Return a patch and its evidence, or no patch when the reader applies the rule already."""
    conditions = rule['conditions']
    require(set(conditions) == {'schema', 'restrictions', *CARRIED} and conditions['restrictions'] == RESTRICTIONS,
            f"unenforced condition: no generated code tests {({k: v for k, v in conditions.items() if k not in {'schema', *CARRIED}} or 'missing restrictions')}")
    require((rule['rule_id'], rule['family']) == ('source-owned-midplane', 'midplane-extrusion'),
            'no reviewed typed source paths for this rule')
    listed = {key: value if isinstance(value, list) else [value] for key, value in conditions.items()}
    require(listed['native_class'] == [paths['owner_class']], 'the source path does not match the proven owner class')
    enums = {f: s for f, s in binding['fields'].items() if 'enum' in s}
    require(len(enums) == 1, 'only a rule with one coded field can be written')
    (field, spec), = enums.items()
    require(set(spec['values']) == {str(paths['end_mode'])}, 'the source path does not match the proven end mode')
    base = checkout(args.repo, work / 'Base', args.reader_revision)
    proven = originals(rule, binding['fields'], work / 'Originals')
    sources = {pin: str(v['path']) for pin, v in proven.items()}
    name = spec['target']
    pause('DURING')
    before = read(base, sources, work / 'ProvenBefore.json', name, work / 'Before')
    require(not any('error' in v for v in before.values()), 'the reader stops on a proven original')
    def observed_on_target(source):
        try:
            return observe(dict(rule, reader_root=str(base)), binding['entry'], source)
        except ValueError as error:
            raise ValueError(f'stale rule: it no longer runs on the target reader: {error}') from error
    observations = both(args.workers, observed_on_target, *((v['path'],) for v in proven.values()))
    units = {f['name']: f['unit'] for f in rule['fields']}
    codes, missing = {c: set() for c in CODES}, set()
    owners = {}
    for (pin, part), observed in zip(proven.items(), observations, strict=True):
        for f, measured in part['fields'].items():
            require(agrees(f, observed[f], measured, units[f]), f'stale rule: on the target reader it no longer gives the measured {f} of {pin}')
        position, step = owner(load((work / 'Before' / (pin + '.json')).read_bytes()), binding, observed)
        owners[pin] = position
        for c in CODES:
            codes[c].add(step['attributes'].get(c))
        for f, s in binding['fields'].items():
            value, existing = neutral(s, part['fields'][f]), step['definition'].get(s['target'])
            if existing is not None and SameValues(existing, value):
                continue
            require(unread(existing), f'the reader gives another {f} for {pin}; a rule never replaces a value')
            require(f in enums, f'the reader lacks {f}, and the rule does not state its typed source path as data')
            missing.add(f)
    if not missing:
        return None, dict(status='already_in_reader', originals=sorted(proven))
    require(all(None not in v for v in codes.values()) and codes['schema_code'] <= set(rule['conditions']['schema'] if isinstance(rule['conditions']['schema'], list)
            else [rule['conditions']['schema']]) and len(codes['family_code']) == len(codes['operation_code']) == 1, 'the proven originals do not share one kind of native operation')
    shown = {str(v['fields'][field]) for v in proven.values()}
    require(shown == set(spec['values']), 'the binding lists a code that no proven original shows')
    codes['schema_code'] = listed['schema']
    restrictions = dict(source_joins=[paths['join_count']], source_owner_graph=[True], source_midplane_end=[True])
    codes = restrictions | {CARRIED[k]: sorted(listed[k] if k == 'native_class' else map(int, listed[k])) for k in CARRIED} | {c: sorted(v) for c, v in codes.items()}

    candidate = checkout(args.repo, work / 'Candidate', args.reader_revision)
    carried = carry(candidate, scope, paths)
    mode = paths['end_mode']
    places = insert(candidate, name, {mode: spec['values'][str(mode)]}, codes)
    require(places, 'the reader has no place that carries this native code; its typed source path is missing')
    places += carried
    files, recipes, left = freeze(args.registry, work / 'Registry', args.reserved, args.recipes)
    Stage(candidate, args.reader_revision, ReaderAllowed, [*recipes, rule['rule_id']])
    staged = Git(candidate, 'write-tree').stdout.strip()
    patch = Git(candidate, 'diff', '--cached', '--full-index', '--no-color', '--no-ext-diff', '--no-renames', args.reader_revision).stdout.encode()
    (work / 'Change.patch').write_bytes(patch)
    Git(base, 'apply', '--check', str(work / 'Change.patch'))

    after = read(candidate, sources, work / 'ProvenAfter.json', name, work / 'After')
    outside(before, after, [neutral(spec, int(k)) for k in spec['values']], rule, base, sources)
    for pin, part in proven.items():
        step = load((work / 'After' / (pin + '.json')).read_bytes())['feature_timeline']['$tuple'][owners[pin]]
        for f, s in binding['fields'].items():
            require(SameValues(step['definition'].get(s['target']), neutral(s, part['fields'][f])), f'failed replay: the patched reader does not give the measured {f} of {pin}')
    first, second = both(args.workers, RepairReader.Replay, (ROOT, base, work / 'Registry', work / 'StagesBefore.json'), (ROOT, candidate, work / 'Registry', work / 'StagesAfter.json'))
    stages = RepairReader.Compare(first, second, {}, {})
    # The captures also hold the lock files of open parts, which are not parts.
    natives = {pin: str(work / 'Registry' / p) for p, pin in files.items() if not Path(p).name.startswith('~$')}
    old, new = both(args.workers, read, (base, natives, work / 'RegistryBefore.json', name), (candidate, natives, work / 'RegistryAfter.json', name))
    changed = outside(old, new, [neutral(spec, int(k)) for k in spec['values']], rule, base, natives)
    Git(candidate, 'diff', '--exit-code', '--')
    require(Git(candidate, 'write-tree').stdout.strip() == staged, 'the patched reader changed during its checks')
    counts = {}
    for row in stages['after'].values():
        counts[row['status']] = counts.get(row['status'], 0) + 1
    return patch, dict(
        status='review_required', files=sorted({p['file'] for p in places}), places=places, guards=codes,
        conditions=conditions,
        checks=dict(scope='passed', proven_originals=sorted(proven), stage_recipes=len(recipes), stage_status=counts, stages_improved=stages['improved'],
                    parameter_changes=len(stages['parameter_changes']), registry_parts=len(natives), registry_parts_changed=changed,
                    registry_parts_stopped=sum('error' in v for v in new.values()), recipes_left_out=left,
                    recipes_selected=sorted(args.recipes) or 'all', registry_sha256=sha256((work / 'Registry/Files.json').read_bytes()).hexdigest()))


def generate(args):
    store, gate = Store(args.store), None
    work, folder = args.output / 'Work', args.output / 'Patches' / f'{args.rule_id}-{args.reader_revision[:12]}'
    # An earlier answer must not outlive a rule that was withdrawn or a check that fails now.
    withdraw(folder)
    remove(work)
    work.mkdir(parents=True)
    os.environ['PYTHONPYCACHEPREFIX'] = str(work / 'Cache')
    try:
        found = store.db.execute('SELECT hash, family FROM candidates WHERE rule_id=?', (args.rule_id,)).fetchall()
        require(len(found) == 1, 'the store does not hold exactly one record of this rule')
        (identity, family), = found
        holds = load(HOLDS.read_bytes())
        require(family not in holds, f'held rule: {family} is {holds.get(family)}')
        stored = store.object(identity)
        def current():
            answer, record = store.lookup(family, stored['conditions'], 'read', args.evidence_level)
            require(answer == identity, 'the store selects another record for this rule')
            return record
        rule = current()
        binding, binding_hash = bound(rule)
        scope_file = HERE / 'ReaderRules' / Path(SCOPE).name
        scope = scope_file.read_bytes()
        paths = source_paths(scope)
        patch, result = build(args, rule, binding, work, scope, paths)
        receipt = dict(result, schema_version=1, rule_id=args.rule_id, family=family, knowledge_sha256=identity, binding_sha256=binding_hash,
                       implementation=rule['implementation'], evaluations=rule['evaluations'], evidence_level=args.evidence_level,
                       proven_on_reader=rule['reader_revision'], reader_revision=args.reader_revision,
                       generator_sha256=sha256(Path(__file__).read_bytes()).hexdigest(), scope_sha256=sha256(scope).hexdigest(),
                       scope_lf_sha256=sha256(scope.replace(b'\r\n', b'\n')).hexdigest(), source_paths=paths, source_paths_sha256=sha256(json.dumps(paths, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
                       patch_sha256=sha256(patch).hexdigest() if patch else None, write_rule=False, native_acceptance='not_established')
        store.steady()
        gate = still(store, args.rule_id)
        current()
        reader_check(rule)
        require(bound(rule)[1] == binding_hash and load(HOLDS.read_bytes()) == holds, 'the binding or the holds changed during the work')
        if patch:
            ready = work / 'Ready'
            ready.mkdir()
            (ready / 'Change.patch').write_bytes(patch)
            atomic(ready / 'Receipt.json', receipt)
            pause('BEFORE_PUBLISH')
        require(scope_file.read_bytes() == scope, 'the typed source scope changed during the work')
        if patch:
            folder.parent.mkdir(exist_ok=True)
            os.replace(ready, folder)
        return dict(receipt, folder=str(folder) if patch else None)
    finally:
        if gate is not None:
            gate.close()
        store.db.close()
        remove(work)


def main():
    if sys.argv[1:2] == ['--read-parts']:
        return read_parts(*map(Path, sys.argv[2:]))
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--store', type=Path, required=True, help='knowledge store folder of the rule chain')
    parser.add_argument('--rule-id', required=True)
    parser.add_argument('--evidence-level', choices=('blind', 'disclosed_disjoint'), default='blind')
    parser.add_argument('--reader-repo', dest='repo', type=Path, default=ROOT, help='repository that holds the reader revision; it is only read')
    parser.add_argument('--reader-revision', type=Sha, required=True)
    parser.add_argument('--registry', type=Path, required=True, help='frozen registry with Files.json, Plans, Captures and Batches; it is only read')
    parser.add_argument('--reserved', type=Path, required=True, help='JSON list of names that are never opened')
    parser.add_argument('--recipe', dest='recipes', action='append', default=[], help='limit the registry replay; the receipt records the limit')
    parser.add_argument('--workers', type=int, choices=(1, 2), default=2, help='reader processes at a time')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', args.rule_id), 'invalid rule identity')
    args.output, args.recipes = args.output.resolve(), set(args.recipes)
    with Lock(args.output / 'Run.lock'):
        try:
            require((args.store / 'Knowledge.sqlite3').is_file(), 'no knowledge store: ' + str(args.store))
            args.registry, args.repo = args.registry.resolve(strict=True), args.repo.resolve(strict=True)
            args.reserved = set(load(args.reserved.read_bytes()))
            hold_children()
            report = generate(args)
        except BaseException:
            withdraw(args.output / 'Patches' / f'{args.rule_id}-{args.reader_revision[:12]}')
            raise
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as exc:
        detail = getattr(exc, 'stderr', None) or ''
        sys.exit('rule to reader refused: ' + type(exc).__name__ + ': ' + (str(exc) + ' ' + detail).strip()[:900])
