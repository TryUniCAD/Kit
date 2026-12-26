# SPDX-License-Identifier: MIT
"""Remove one implemented rule from a temporary reader, let the tool write it again, and damage each thing it depends on."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1]), str(HERE.parents[2])]
from RepairVerification import Git
from RuleToReader import RESTRICTIONS, checkout, remove

RULE = 'source-owned-midplane'
CORE = 'src/convert/adapters/solidworks/Core/'
CARRIED = 'else f"native:{Operation.termination_code}"'
RECIPE = 'extrude-midplane'
GUARDS = '''
import sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, sys.argv[1] + '/src')
from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core import Adapter
from convert.adapters.solidworks.Core.Adapter import BuildExtrude, NativePartModel, OperationAttrs
from convert.adapters.solidworks.Core.TypedResolved import ReadMidplaneScope as scope
archive = SldprtArchive.from_bytes(Path(sys.argv[2]).read_bytes())
def join():
    return next(o for o in NativePartModel(archive, None).operations if o.kind == 'join')
operation = join()
def ends(changed=operation, **change):
    changed = replace(changed, **change)
    return [getattr(BuildExtrude(changed).end_condition, 'value', BuildExtrude(changed).end_condition), OperationAttrs(changed)['end_condition']]
assert ends() == ['mid_plane'] * 2, ends()
for change in (dict(source_generation=18000), dict(source_generation=None), dict(source_container_version=3), dict(source_class='moCut_c'),
               dict(schema_code=1), dict(family_code=1), dict(operation_code=2), dict(source_joins=2), dict(source_owner_graph=False), dict(source_midplane_end=False)):
    assert ends(**change) == ['native:6'] * 2, (change, ends(**change))

decode = Adapter.DecodeNativeModel
def twice(*args, **options):
    model = decode(*args, **options)
    first = next(o for o in model.operations if o.kind == 'join')
    return replace(model, operations=(*model.operations, replace(first, object_id=max(f.object_id for f in model.features) + 1)))
Adapter.DecodeNativeModel = twice
second = join()
assert second.source_joins == 2 and ends(second) == ['native:6'] * 2, ('two joins', ends(second))
Adapter.DecodeNativeModel = decode

link = scope.ReadNativeLink
def damaged(change):
    def read(*args, **options):
        value = link(*args, **options)
        return change(value, next(n for n in value.ResolvedValue.RootsValue if n.ClassValue.NameValue == 'moExtrusion_c').FieldsValue) or value
    scope.ReadNativeLink = read
    changed = join()
    scope.ReadNativeLink = link
    assert ends(changed) == ['native:6'] * 2, ends(changed)
    return changed.source_owner_graph, changed.source_midplane_end
for name, value in (('f20', object()), ('f138', object()), ('fd0', object()), ('fb8', 1), ('f130', 1), ('f88', 1), ('f08', 0), ('f28', dict(n=1, items=[dict(o=None)]))):
    assert damaged(lambda _, boss: boss['f818'].FieldsValue.update({name: value})) == (True, False), name
assert damaged(lambda _, boss: boss['f818'].FieldsValue['f140'].FieldsValue.update(t=1)) == (True, False), 'offset start'
assert damaged(lambda value, _: replace(value, ResolvedValue=replace(value.ResolvedValue, ReportValue=dict(value.ResolvedValue.ReportValue, completed=False)))) == (False, False), 'incomplete graph'
assert damaged(lambda value, _: replace(value, ResolvedValue=replace(value.ResolvedValue, ReportValue=dict(value.ResolvedValue.ReportValue, provisional_schemas=['x'])))) == (False, False), 'provisional graph'
assert damaged(lambda _, boss: boss['f60']['list'].update(n=0, items=[])) == (False, False), 'no profile owner'
assert ends(join()) == ['mid_plane'] * 2
'''


def require(value, message):
    if not value:
        raise AssertionError(message)


def commit(tree, message):
    fixed = dict(os.environ, GIT_AUTHOR_NAME='check', GIT_AUTHOR_EMAIL='check@invalid', GIT_COMMITTER_NAME='check', GIT_COMMITTER_EMAIL='check@invalid',
                 GIT_AUTHOR_DATE='2026-01-01T00:00:00Z', GIT_COMMITTER_DATE='2026-01-01T00:00:00Z')
    subprocess.run(['git', '-C', str(tree), 'commit', '--quiet', '--no-verify', '--no-gpg-sign', '-am', message], check=True, env=fixed, capture_output=True)
    return Git(tree, 'rev-parse', 'HEAD').stdout.strip()


def edit(path, pattern, replacement, places=1):
    text = path.read_bytes().decode()
    changed, count = re.subn(pattern, lambda _: replacement, text)
    require(count == places, f'{path.name}: expected {places} places, found {count}')
    path.write_bytes(changed.encode())


def readers(folder, revision):
    """The same reader without the rule, one that cannot take its value, one with a wrong mapping, and one that decodes the code differently."""
    tree = checkout(ROOT, folder, revision)
    def forget(member):
        return r'else \(\s+' + re.escape(member) + r'\s+if Operation\.termination_code == 6\s+' + re.escape(CARRIED) + r'\s+\)'
    edit(tree / CORE / 'Adapter.py', forget('ExtrusionEndCondition.MID_PLANE'), CARRIED)
    edit(tree / CORE / 'LengthAttrs.py', forget('"mid_plane"'), CARRIED)
    removed = commit(tree, 'remove the midplane rule')
    edit(tree / CORE / 'Adapter.py', r'    Extrusion = BuildExtrude\(Operation\)\n',
         '    Extrusion = BuildExtrude(Operation)\n    if Extrusion is not None and Extrusion.end_condition == ExtrusionEndCondition.MID_PLANE:\n'
         '        raise ValueError("damaged reader")\n')
    failing = commit(tree, 'stop on the rule value')
    Git(tree, 'checkout', '--quiet', '--detach', revision)
    edit(tree / CORE / 'Adapter.py', r'ExtrusionEndCondition\.MID_PLANE', 'ExtrusionEndCondition.UP_TO_FIRST')
    wrong = commit(tree, 'map the code to another value')
    Git(tree, 'checkout', '--quiet', '--detach', revision)
    edit(tree / CORE / 'Native.py', r'termination_code=EndData\.termination_code if EndData else None,', 'termination_code=None,', 2)
    return tree, dict(removed=removed, failing=failing, wrong=wrong, stale=commit(tree, 'decode the code differently'))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--rule-reader', type=Path, required=True, help='clean checkout of the reader on which the rule was proven')
    parser.add_argument('--reader-revision', required=True, help='reader that receives the change')
    parser.add_argument('--registry', type=Path, required=True)
    parser.add_argument('--reserved', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True, help='new folder; keep its path short on Windows')
    args = parser.parse_args()
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    os.environ['PYTHONPYCACHEPREFIX'] = str(root / 'cache')
    evidence = root / 'evidence'
    shutil.copytree(ROOT / 're/automation/Acceptance/SecondFamilyMidplane', evidence)
    direction = ROOT / 're/automation/Acceptance/PrincipalBossDirection/Run'

    def chain(folder, store):
        run = subprocess.run([sys.executable, '-B', str(HERE / 'RunRuleChain.py'), '--record', str(folder / 'Knowledge.json'), '--evaluations', str(folder),
                              '--store', str(store), '--prepare', '--reader-root', str(args.rule_reader), '--evidence-level', 'disclosed_disjoint'], capture_output=True, text=True)
        require(run.returncode in (0, 3), 'rule chain: ' + run.stderr)
        return json.loads(run.stdout)['verdict']['verdict']

    texts = {'unknown': 'single join, ordinary blind end and complete typed owner graph', 'altered': RESTRICTIONS + ' '}
    for label, text in texts.items():
        shutil.copytree(evidence, root / (label + '-evidence'))
        record = root / (label + '-evidence/Knowledge.json')
        value = json.loads(record.read_bytes())
        value['conditions']['restrictions'] = text
        record.write_text(json.dumps(value), encoding='utf-8')
    with ThreadPoolExecutor(2) as pool:
        verdicts = list(pool.map(chain, (evidence, direction, *(root / (t + '-evidence') for t in texts)), (root / 'rules', root / 'direction', *(root / t for t in texts))))
    require(verdicts == ['validated', 'held', 'validated', 'validated'], 'unexpected verdicts: ' + str(verdicts))
    tree, revisions = readers(root / 'reader', args.reader_revision)

    def start(label, reader, store='rules', rule=RULE, level='disclosed_disjoint', env=None, output=None):
        argv = [sys.executable, '-B', str(HERE / 'RuleToReader.py'), '--store', str(root / store / 'Knowledge'), '--rule-id', rule, '--evidence-level', level,
                '--reader-repo', str(tree), '--reader-revision', revisions.get(reader, args.reader_revision), '--registry', str(args.registry),
                '--reserved', str(args.reserved), '--recipe', RECIPE, '--workers', '1', '--output', str(output or root / label)]
        return subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=dict(os.environ, **(env or {})))

    def finish(process):
        out, err = process.communicate(timeout=1800)
        return process.returncode, out, err

    def patch(label):
        folder = root / label / 'Patches' / f"{RULE}-{revisions['removed'][:12]}"
        return {p.name: p.read_bytes() for p in folder.iterdir()} if folder.is_dir() else None

    def empty(label):
        return not (root / label / 'Work').exists() and not list((root / label / 'Patches').glob('*'))

    def refused(label, message, *start_args, **options):
        code, out, err = finish(start(label, *start_args, **options))
        require(code == 1 and message in err and not out and empty(label), f'{label}: {code} {out[-400:]} {err}')
        print(label + ': refused: ' + err.strip()[:170], flush=True)

    def killed(label, stage):
        """Stop the run at a stage, kill it, and require that no patch and no reader process is left."""
        marker = root / (label + '.marker')
        process = start(label, 'removed', env={'RULE_TO_READER_TEST_' + stage: str(marker)})
        deadline = time.monotonic() + 1800
        while not marker.exists() and process.poll() is None and time.monotonic() < deadline:
            time.sleep(.05)
        require(marker.exists(), label + ' never reached its stage: ' + (process.communicate()[1] if process.poll() is not None else 'timeout'))
        process.kill()
        process.communicate()
        marker.unlink()
        require(patch(label) is None, label + ': a killed run left a patch')

    def proven():
        code, out, err = finish(start('Proven', 'removed'))
        require(code == 0, 'proven rule: ' + err)
        report = json.loads(out)
        files = patch('Proven')
        require(report['status'] == 'review_required' and set(files) == {'Change.patch', 'Receipt.json'} and sha256(files['Change.patch']).hexdigest() == report['patch_sha256'],
                'proven rule: ' + out)
        require(report['knowledge_sha256'] and report['reader_revision'] == revisions['removed'] and report['checks']['registry_parts_changed'], 'receipt lacks its evidence')
        print(f"Proven: patch for {len(report['places'])} places; {len(report['checks']['proven_originals'])} proven originals and "
              f"{report['checks']['registry_parts']} registry parts checked", flush=True)
        patched = checkout(tree, root / 'patched', revisions['removed'])
        (root / 'Change.patch').write_bytes(files['Change.patch'])
        Git(patched, 'apply', str(root / 'Change.patch'))
        part = next(p for p in sorted((args.registry / 'Batches').rglob(RECIPE + '-*.SLDPRT')) if RECIPE == p.parent.name)
        run = subprocess.run([sys.executable, '-c', GUARDS, str(patched), str(part)], capture_output=True, text=True)
        require(run.returncode == 0, 'the patch reaches outside the proven conditions: ' + run.stderr)
        remove(patched)
        print('Conditions: another generation, container, class, schema or operation keeps its native code; so do two joins, another end and an incomplete owner graph', flush=True)
        killed('Proven', 'BEFORE_PUBLISH')
        print('Killed before publication: the earlier patch is withdrawn and no new one is left', flush=True)
        code, _, err = finish(start('Proven', 'removed'))
        require(code == 0 and patch('Proven') == files, 'a repeated run gives other bytes: ' + err)
        print('Repeated after the kill: identical patch and receipt', flush=True)
        refused('Proven', 'no knowledge store', 'removed', store='missing')

    def elsewhere():
        killed('Killed', 'DURING')
        code, out, err = finish(start('Killed', 'live'))
        require(code == 0 and json.loads(out)['status'] == 'already_in_reader' and empty('Killed'), 'live reader: ' + out + err)
        print('Killed during the work, then run on the live reader: rule already there, no patch, nothing left', flush=True)
        refused('FailedReplay', 'the patch changes how a part stops', 'failing')
        refused('Conflict', 'a rule never replaces a value', 'wrong')
        refused('Stale', 'stale rule', 'stale')
        refused('Held', 'held rule', 'removed', store='direction', rule='principal-boss-direction-4')
        refused('UnknownRestriction', 'unenforced condition', 'removed', store='unknown')
        refused('AlteredRestriction', 'unenforced condition', 'removed', store='altered')
        refused('BlindLevel', 'requires explicit acceptance', 'removed', level='blind')
        refused('Unproven', 'exactly one record', 'removed', rule='never-proven')

    with ThreadPoolExecutor(2) as pool:
        for job in [pool.submit(proven), pool.submit(elsewhere)]:
            job.result()

    shutil.copytree(root / 'rules', root / 'withdrawn')
    with sqlite3.connect(root / 'withdrawn/Knowledge/Knowledge.sqlite3') as db:
        db.execute('INSERT INTO pending VALUES (?, ?)', (RULE, 'newer-attempt'))
    refused('Withdrawn', 'unfinished evaluation', 'removed', store='withdrawn')
    target = evidence / 'Validation.json'
    raw = target.read_bytes()
    target.write_bytes(raw.replace(b'0.00735', b'0.00736'))
    require(target.read_bytes() != raw, 'the evidence was not altered')
    refused('Altered', 'changed', 'removed')
    target.write_bytes(raw)
    remove(root / 'reader')
    print(json.dumps(dict(result='PASS', evidence_level='disclosed_disjoint, not blind', gaps_closed=0, native_acceptance='not_established')))


if __name__ == '__main__':
    main()
