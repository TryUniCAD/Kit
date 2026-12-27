# SPDX-License-Identifier: MIT

from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("run the exercise without Python optimization")

HERE = Path(__file__).resolve().parent
CLI = HERE / 'CompareProgramPins.py'
BASE = 're/automation/InferenceGrid/Authoring/Independent/'
CAPTURE = 're/automation/CaptureTools/'
API = 're/solidworks/PlannerCatalog/Sources/ApiSnapshot.json'


def git(root, *args, data=None):
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
    return subprocess.check_output(['git', '-c', 'core.hooksPath=.git/no-hooks', '-C', str(root), *args],
                                   input=data, stderr=subprocess.PIPE, env=env, timeout=30).strip().decode()


def write(root, path, raw):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)


def write_json(path, value):
    path.write_text(json.dumps(value), encoding='utf-8')


def remove_fixture_blob(candidate, revision, name):
    oid = git(candidate, 'rev-parse', f'{revision}:{name}')
    blob = candidate / '.git' / 'objects' / oid[:2] / oid[2:]
    blob.chmod(stat.S_IREAD | stat.S_IWRITE)
    blob.unlink()


def run(root, revision, *histories):
    args = [sys.executable, '-B', str(CLI), '--candidate-checkout', str(root), '--candidate-revision', revision]
    for path in histories:
        args += ['--history', str(path)]
    return subprocess.run(args, capture_output=True, text=True, timeout=60, check=False)


def smoke(home):
    candidate = home / 'candidate'
    candidate.mkdir()
    git(candidate, 'init', '--quiet')
    direct_program = CAPTURE + 'LocalProgram.py'
    script_program = CAPTURE + 'LocalProgram.cs'
    root_program = CAPTURE + 'Catalogue/Recipes/local-program.json'
    out_of_scope = ('re/automation/Corpus.json', CAPTURE + 'Catalogue/Recipes/archive-evidence.json')
    unrelated = BASE + 'Unrelated.py'
    unchanged = BASE + 'RecordClasses.py'
    vanished = BASE + 'FolderRecords.py'
    archived_link = BASE + 'ManagerAppearance.py'
    record = (b'import ConfigLengthReplay\n'
              b'raise RuntimeError("candidate code must never execute")\n')
    files = {
        BASE + 'DecisionWorker.py': ('import RecordClasses\nimport GapProgress\n' + repr(API) + '\n' +
                                    '\n'.join(map(repr, out_of_scope)) + '\n').encode(),
        unchanged: record,
        BASE + 'GapProgress.py': b'raise RuntimeError("queue source omitted by pin logic")\n',
        BASE + 'ConfigLengthReplay.py': b'answer = 12\n',
        BASE + 'FormerPeer.py': b'was previously imported',
        unrelated: b'answer = 4\n',
        direct_program: b'answer = 5\n',
        script_program: b'class LocalProgram {}\n',
        root_program: b'{"value":6}\n',
        API: b'{"value":7}\n',
        out_of_scope[0]: b'{"synthetic":8}\n',
        out_of_scope[1]: b'{"synthetic":9}\n',
    }
    for name, raw in files.items():
        write(candidate, name, raw)
    git(candidate, 'add', '--all')
    link_blob = git(candidate, 'hash-object', '-w', '--stdin', data=b'ignored external path')
    git(candidate, 'update-index', '--add', '--cacheinfo', f'120000,{link_blob},{archived_link}')
    git(candidate, '-c', 'user.name=Smoke', '-c', 'user.email=smoke@example.invalid', '-c', 'commit.gpgsign=false',
        'commit', '--quiet', '-m', 'synthetic diagnostic fixture')
    revision = git(candidate, 'rev-parse', 'HEAD')
    write(candidate, unchanged, b'local worktree edit must not change the pinned hash\n')
    for name in (*out_of_scope, unrelated, BASE + 'GapProgress.py', archived_link):
        remove_fixture_blob(candidate, revision, name)

    decision_meta = {'gap': 'synthetic-gap', 'decision': 'read_folder_record', 'reader_revision': 'synthetic-reader'}
    history = home / 'Decision.json'
    receipt = dict(decision_meta, schema_version=1, tools={
        BASE + 'DecisionWorker.py': '0' * 64,
        unchanged: sha256(record).hexdigest(),
        vanished: '1' * 64,
        CAPTURE + 'DeletedTool.cs': 'b' * 64,
        BASE + 'FormerImport.py': '8' * 64,
        CAPTURE + '../Outside.py': '9' * 64,
        BASE + 'FormerPeer.py': '0' * 64,
        archived_link: '2' * 64,
        out_of_scope[0]: '3' * 64,
        out_of_scope[1]: '4' * 64,
        API: '6' * 64,
        str(home / 'unread-evidence.json'): '5' * 64,
    }, finding={'file': str(home / 'unread-evidence.json')})
    write_json(history, receipt)
    identity = home / 'Identity.json'
    write_json(identity, dict(decision_meta, phase=None, worker='7' * 64, sources=['8' * 64],
                              experiment='9' * 64, evidence='a' * 64, returned='b' * 64))

    valid = run(candidate, revision, history, identity)
    assert valid.returncode == 0, valid.stderr
    report = json.loads(valid.stdout)
    assert report['candidate_revision'] == revision
    results, opaque = report['histories']
    assert results['history_sha256'] == sha256(history.read_bytes()).hexdigest()
    changes = {row['path']: row for row in results['tool_comparison']}
    assert {path: row['status'] for path, row in changes.items()} == {
        CAPTURE + 'DeletedTool.cs': 'absent_at_candidate',
        BASE + 'FormerImport.py': 'absent_at_candidate',
        BASE + 'FormerPeer.py': 'changed',
        BASE + 'DecisionWorker.py': 'changed', unchanged: 'unchanged', vanished: 'absent_at_candidate', API: 'changed',
    }
    assert changes[BASE + 'DecisionWorker.py']['candidate_sha256'] == sha256(files[BASE + 'DecisionWorker.py']).hexdigest()
    assert changes[vanished]['candidate_sha256'] is None
    assert changes[API]['candidate_sha256'] == sha256(files[API]).hexdigest()
    assert results['unverifiable']['historical_tool_pins_outside_comparison'] == 5
    assert opaque['unverifiable']['historical_worker_pin'] == 'aggregate only'
    assert opaque['tool_comparison'] == []
    assert set(results['candidate_program_paths_without_historical_pins']) == {
        BASE + 'ConfigLengthReplay.py', direct_program, script_program, root_program,
    }
    assert 'unread-evidence.json' not in valid.stdout
    assert 'retry' not in valid.stdout and '7' * 64 not in valid.stdout
    assert run(candidate, revision, history, identity).stdout == valid.stdout

    wrong_pin = run(candidate, '0' * len(revision), history)
    assert wrong_pin.returncode == 2 and 'must match the supplied commit' in wrong_pin.stderr and not wrong_pin.stdout
    bad = home / 'Bad.json'
    write_json(bad, dict(receipt, tools={unchanged: 'not a digest'}))
    bad_history = run(candidate, revision, bad)
    assert bad_history.returncode == 2 and 'SHA-256' in bad_history.stderr and not bad_history.stdout
    bad.write_text('{"gap":"one","gap":"two"}', encoding='utf-8')
    duplicate = run(candidate, revision, bad)
    assert duplicate.returncode == 2 and 'duplicate JSON key' in duplicate.stderr and not duplicate.stdout

    remove_fixture_blob(candidate, revision, root_program)
    unavailable = run(candidate, revision, history)
    assert unavailable.returncode == 2 and 'program blob unavailable' in unavailable.stderr and not unavailable.stdout


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='SyntheticSmoke-', dir=HERE) as folder:
        smoke(Path(folder))
    print('PASS: pinned bytes, tool deltas, source pin traversal, excluded payloads, opaque job identity, deterministic CLI and four refusals')
