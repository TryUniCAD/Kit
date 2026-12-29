# SPDX-License-Identifier: MIT
"""Exercise scoped folder and class wakes against the real scheduler with a recording worker."""

from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


def write(path, data):
    path.write_text(json.dumps(data), encoding='utf-8')


def exercise(root, scope, decision):
    plan_command = 'plan-' + scope
    wake_command = 'wake-' + scope
    tool = Path(__file__).resolve().with_name('GapProgress.py')
    config, selection, ranking, stop, store = (root / n for n in ('Config.json', 'Selection.json', 'Ranking.json', 'Stop', 'Store'))
    worker = root / 'Record.py'
    worker.write_text("""import hashlib, json, os, sys
from pathlib import Path
if os.environ['GAP_INDEX'] == '1':
    listing = Path(sys.argv[sys.argv.index('--intake') + 1]) / 'Current.json'
    assert hashlib.sha256(listing.read_bytes()).hexdigest() == os.environ['GAP_INTAKE_SHA256']
else:
    assert 'GAP_INTAKE_SHA256' not in os.environ
job = os.environ['GAP_JOB']
with Path('Calls').open('a') as f:
    print(job, os.environ['GAP_INDEX'], file=f)
result = dict(job=job, outcome='waiting_evidence', reason='synthetic only', evidence=[])
Path(os.environ['GAP_RESULT']).write_text(json.dumps(result))
""", encoding='utf-8')
    gaps = ['a' * 16, 'b' * 16]
    rows = [dict(gap=g, sources=[g * 4], usable_sources=[g * 4], owner={'native_type': kind},
                 files=1, designs=1, blocked=0, stage='record', reason='synthetic')
            for g, kind in zip(gaps, ('History', 'Comments'))]
    write(ranking, dict(schema_version=1, ranked=rows, reader_revision='c' * 40,
                        rule_sha256='d' * 64, capture_authorized=False))
    decisions = [dict(row, decision=decision, next='inspect', capture_authorized=False) for row in rows]
    write(selection, dict(schema_version=1, capture_authorized=False, decisions=decisions,
                          ranking_sha256=sha256(ranking.read_bytes()).hexdigest()))
    write(config, dict(store=str(store), stop_marker=str(stop), selection=str(selection), ranking=str(ranking),
                       workers={decision: [sys.executable, '-IB', str(worker)]}))

    def command(*args, refuse=False):
        result = subprocess.run([sys.executable, '-IB', str(tool), '--config', str(config), *args],
                                capture_output=True, timeout=30)
        if refuse:
            assert result.returncode == 1 and not result.stdout and b'gap progress refused' in result.stderr, result
        else:
            assert result.returncode == 0, result.stderr
            return json.loads(result.stdout)

    calls = root / 'Calls'
    legacy = command(plan_command, '--gap', gaps[1])
    assert 'intake_sha256' not in legacy
    cfg = json.loads(config.read_bytes())
    cfg['workers'][decision].extend(['--intake', str(root)])
    write(config, cfg)
    pointer = root / 'Current.json'
    write(pointer, dict(files={'original.SLDPRT': gaps[1] * 4}))
    first = command(plan_command, '--gap', gaps[1])
    assert first['intake_sha256'] == sha256(pointer.read_bytes()).hexdigest()
    write(pointer, dict(files={'renamed.SLDPRT': gaps[1] * 4}))
    command(wake_command, '--gap', gaps[1], '--plan-sha256', first['plan_sha256'], refuse=True)
    assert not calls.exists() and not store.exists()
    command(plan_command, '--gap', '0' * 16, refuse=True)
    plan = command(plan_command, '--gap', gaps[1])
    if scope == 'class':
        assert plan['decision'] == 'identify_class'
        command('wake-folder', '--gap', gaps[1], '--plan-sha256', plan['plan_sha256'], refuse=True)
    else:
        assert 'decision' not in plan
        command('wake-class', '--gap', gaps[1], '--plan-sha256', plan['plan_sha256'], refuse=True)
    assert plan['rank'] == 1 and plan['capture_authorized'] is False
    wake = [wake_command, '--gap', gaps[1], '--plan-sha256', plan['plan_sha256']]
    command('wake', '--gap', gaps[1], refuse=True)
    command(wake_command, '--gap', gaps[0], '--plan-sha256', plan['plan_sha256'], refuse=True)
    for path in (selection, config, worker):
        raw = path.read_bytes()
        path.write_bytes(raw + b'\n')
        command(*wake, refuse=True)
        path.write_bytes(raw)
    assert not calls.exists() and not store.exists()
    stop.touch()
    assert command(*wake)['status'] == 'stopped' and not calls.exists()
    stop.unlink()
    for _ in range(2):
        report = command(*wake)
        assert report['next_action']['gap'] == gaps[0] and report['accepted_capabilities'] == 0
        assert calls.read_text().splitlines() == [plan['job'] + ' 1']
    with closing(sqlite3.connect((store / 'ledger.sqlite3').as_uri() + '?mode=ro', uri=True)) as db:
        sessions = db.execute('SELECT job,phase,pin FROM gap_sessions').fetchall()
        assert len(sessions) == 1 and sessions[0][:2] == (plan['job'], 'published')
        assert json.loads(sessions[0][2])[scope + '_plan_sha256'] == plan['plan_sha256']
    command('wake')
    assert [line.split()[1] for line in calls.read_text().splitlines()] == ['1', '0']
    print('scoped dispatch, pin changes, stop, unchanged repeat and ordinary wake passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('run without optimization')
    for scope, decision in [('folder', 'read_folder_record'), ('class', 'identify_class')]:
        with tempfile.TemporaryDirectory(prefix=scope + '-plan-') as name:
            exercise(Path(name).resolve(), scope, decision)
