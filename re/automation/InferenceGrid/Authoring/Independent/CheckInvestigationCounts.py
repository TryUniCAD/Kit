# SPDX-License-Identifier: MIT
"""Exercise report counts with generated rankings and separate controller and worker processes."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def write(path, value):
    path.write_text(json.dumps(value), encoding='utf-8')
    return sha256(path.read_bytes()).hexdigest()


def worker():
    job = os.environ['GAP_JOB']
    path = Path(os.environ['GAP_RESULT'])
    row = json.loads(Path(os.environ['GAP_SELECTION']).read_bytes())['decisions'][int(os.environ['GAP_INDEX'])]
    evidence = path.with_name('Decision.json')
    records = [dict(sha256=pin, feature='feature:1', native_class='Example') for pin in row['sources']]
    report = dict(schema_version=1, decision=row['decision'], gap=row['gap'], reader_revision='generated',
                  refused=[], capture_authorized=False, status='resolved', gap_status='open', sources=row['sources'],
                  finding=dict(native_class='Example', records=records + records[:1]))
    if row['gap'] == 'unproven':
        report['finding'] = {}
        report.pop('gap_status')
    pin = write(evidence, report)
    write(path, dict(job=job, outcome='completed', reason='generated process evidence',
                     evidence=[dict(path=str(evidence), sha256=pin)]))


def run(script, *args, code=0):
    result = subprocess.run([sys.executable, '-B', str(HERE / script), *args], capture_output=True, text=True, timeout=90)
    if result.returncode != code:
        raise ValueError(result.stderr + result.stdout[:1000])
    return result.stdout


def check(root):
    root.mkdir(parents=True, exist_ok=False)
    ranking, selection, config = (root / name for name in ('Ranking.json', 'Selection.json', 'Config.json'))
    store = root / 'store'
    pins = ['a' * 64, 'b' * 64]
    ranked = [dict(gap=name, stage='record', sources={pin: dict(features=['feature:1']) for pin in pins},
                   usable_sources=pins) for name in ('first', 'second', 'unproven')]
    binding = write(ranking, dict(schema_version=1, capture_authorized=False, reader_revision='generated', ranked=ranked))
    decisions = [dict(row, sources=pins, capture_authorized=False, decision='identify_class', next='inspect') for row in ranked]
    write(selection, dict(schema_version=1, capture_authorized=False, ranking_sha256=binding, decisions=decisions))
    write(config, dict(ranking=str(ranking), selection=str(selection), store=str(store), stop_marker=str(root / 'Stop'),
                       workers=dict(identify_class=[sys.executable, '-B', str(Path(__file__).resolve()), '--worker'])))
    def status(*args, code=0):
        return json.loads(run('PipelineStatus.py', *args, '--json', code=code))['pipeline']['investigations']
    def wake():
        run('GapProgress.py', '--config', config, 'wake')
        return status('--config', config)
    first = wake()
    if first['completed_investigations'] != 1 or first['resolved_records'] != 2 or first['original_gaps_closed'] != 0:
        raise ValueError(first)
    second = wake()
    if second != dict(first, completed_investigations=2):
        raise ValueError(second)
    text = run('PipelineStatus.py', '--config', config)
    if 'completed investigations: 2 | resolved records: 2 | original gaps closed: 0' not in text:
        raise ValueError(text)
    mixed = wake()
    if (mixed['completed_investigations'] != 3 or mixed['resolved_records'] is not None
            or mixed['original_gaps_closed'] is not None or mixed['confirmed_resolved_records'] != 2 or mixed['investigations_without_record_proof'] != 1):
        raise ValueError(mixed)
    cache = store / 'GapProgress.json'
    write(cache, dict(json.loads(cache.read_bytes()), investigations=first))
    cached = status('--store', store, code=3)
    if any(v is not None for v in cached.values()) or 'resolved records: unknown' not in run('PipelineStatus.py', '--store', store, code=3):
        raise ValueError(cached)
    for path in (store / 'gap-attempts').glob('*/Decision.json'):
        if json.loads(path.read_bytes())['gap'] != 'unproven':
            write(path, {})
    damaged = status('--config', config)
    if damaged['completed_investigations'] != 1 or damaged['resolved_records'] is not None or damaged['confirmed_resolved_records']:
        raise ValueError(damaged)
    print(json.dumps(dict(first=first, second=second, mixed=mixed, cached=cached, damaged=damaged), indent=2))


if __name__ == '__main__':
    if sys.argv[1:] == ['--worker']:
        worker()
    else:
        check(Path(sys.argv[1]).resolve())
