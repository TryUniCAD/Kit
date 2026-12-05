# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import sys
import subprocess
import sqlite3
from contextlib import closing


def inspect(request, root, revision):
    expected = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', revision, '--', 're/automation'], cwd=root, text=True).splitlines()
    tracked = {name for name in expected if Path(name).suffix in {'.py', '.cs', '.ps1', '.json'}}
    actual = {name.relative_to(root).as_posix() for name in (root / 're/automation').rglob('*') if name.suffix in {'.py', '.cs', '.ps1', '.json'}}
    if tracked != actual:
        raise ValueError('verifier source roster differs from pinned revision')
    for name in tracked:
        source = root / name
        if source.is_symlink() or source.is_junction() or any(parent.is_symlink() or parent.is_junction() for parent in source.parents if parent.is_relative_to(root)):
            raise ValueError('linked verifier source is forbidden')
    subprocess.run(['git', 'diff', '--exit-code', revision, '--', 're/automation'], cwd=root, stdout=subprocess.DEVNULL, check=True)
    sys.path.insert(0, str(root / 're/automation'))
    from InferenceGrid.Authoring.SolidSources import ReadSolidPins
    from CaptureTools.Catalogue.SolidWorks.DesktopCheckpoints import CatalogueCheckpoints, file_pin, owned_path
    from Records import digest, read_record

    pins = ReadSolidPins(revision, root)
    run = Path(request['original_run']).resolve(strict=True)
    key = request['producer_result_sha256']
    if len(key) != 64 or any(c not in '0123456789abcdef' for c in key):
        raise ValueError('invalid producer result digest')
    artifact = owned_path(run, f'Store/objects/{key[:2]}/{key}')
    if file_pin(artifact) != key:
        raise ValueError('producer result content differs')
    accepted = read_record(artifact)
    records = accepted['result']['records']
    if (accepted.get('session_version') != 1 or accepted['result']['outcome'] != 'completed'
        or records['application'] != 'solidworks'
        or records['execution']['tool_version'] != request['producer_revision']):
        raise ValueError('producer result is not an accepted solidworks capture')
    if revision == request['producer_revision'] and pins != records['source_pins']:
        raise ValueError('producer source pins differ from original execution')
    database = owned_path(run, 'Store/ledger.sqlite3')
    with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
        row = db.execute("SELECT receipt FROM jobs WHERE id=? AND result=? AND state='completed'", (accepted['receipt']['job_id'], key)).fetchone()
    if row is None:
        raise ValueError('producer artifact is not a completed controller result')
    receipt_path = owned_path(run, f'Store/objects/{row[0][:2]}/{row[0]}')
    if file_pin(receipt_path) != row[0]:
        raise ValueError('producer controller receipt digest differs')
    receipt = read_record(receipt_path)
    if (receipt['result_sha256'] != key or receipt['outcome'] != 'completed'
        or receipt['tool_version'] != request['producer_revision']
        or receipt['fingerprint'] != records['execution']['fingerprint']):
        raise ValueError('producer controller acceptance binding differs')
    host = read_record(owned_path(run, 'SolidWorksHost.json'))
    binding = {'execution': records['execution'], 'source_pins_sha256': digest(records['source_pins']),
               'host_sha256': digest(host), 'native_binaries_sha256': {
                   name: file_pin(Path(host[name]).resolve(strict=True)) for name in ('executable', 'interop_assembly')}}
    inspector = CatalogueCheckpoints.__new__(CatalogueCheckpoints)
    inspector.run, inspector.binding = run, binding
    inspector.stock = Path(request['producer_root']).resolve(strict=True) / 're/solidworks/examples/.SLDPRT/example.SLDPRT'
    cases = {digest(row['case']): row['case'] for row in records['cases'].values()}
    if not cases or len(cases) != len(records['cases']):
        raise ValueError('producer case roster is empty or repeated')
    inspections, reports = [], {}
    folder = owned_path(run, 'NativeCheckpoints/' + digest(binding))
    for checkpoint in sorted(folder.glob('*.json')):
        raw = read_record(owned_path(folder, checkpoint.name))
        if checkpoint.stem != digest(raw) or raw['binding_sha256'] != digest(binding) or raw['exhausted'] is not None:
            raise ValueError('checkpoint digest binding or exhaustion differs')
        capture = owned_path(run, raw['capture'])
        relative = capture.relative_to(run)
        if len(relative.parts) != 3 or relative.parts[0] != 'NativeAttempts' or capture.name != 'Capture':
            raise ValueError('checkpoint is not a native attempt')
        current, found = inspector._inspect(capture, owned_path(capture, raw['group_manifest']), set(cases), None)
        if {k:v for k,v in raw.items() if k != 'outcomes'} != {k:v for k,v in current.items() if k != 'outcomes'}:
            raise ValueError('checkpoint evidence changed')
        if reports.keys() & found.keys():
            raise ValueError('overlapping checkpoint cases')
        if revision == request['producer_revision'] and current != raw:
            raise ValueError('producer no longer reproduces original checkpoint verdict')
        if revision == request['verifier_revision'] and any(value is not None for value in current['outcomes'].values()):
            raise ValueError('corrected verifier still rejects a captured case')
        reports.update(found)
        inspections.append({'checkpoint_sha256': checkpoint.stem, 'file_sha256': file_pin(checkpoint),
                            'original': raw, 'current': current})
    if set(reports) != set(cases):
        raise ValueError('checkpoints do not cover every producer case')
    if ReadSolidPins(revision, root) != pins or file_pin(artifact) != key:
        raise ValueError('source or producer evidence changed during verification')
    return {'producer_controller_receipt': receipt, 'producer_controller_receipt_sha256': row[0], 'source_pins': pins, 'producer_source_pins': records['source_pins'], 'producer_execution': records['execution'],
            'binding': binding, 'inspections': inspections, 'reports': reports}


if __name__ == '__main__':
    request = json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(inspect(request, Path(sys.argv[2]).resolve(strict=True), sys.argv[3]), sort_keys=True))
