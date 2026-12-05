# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import re
import subprocess
import sys


def validate_request(request):
    required = {'schema', 'original_run', 'producer_root', 'producer_revision', 'verifier_root', 'verifier_revision', 'producer_result_sha256'}
    if set(request) != required or type(request['schema']) is not int or request['schema'] != 1:
        raise ValueError('invalid capture reverification request')
    for key in ('producer_revision', 'verifier_revision'):
        if not isinstance(request[key], str) or re.fullmatch('[0-9a-f]{40}', request[key]) is None:
            raise ValueError('reverification requires immutable source revisions')
    if request['producer_revision'] == request['verifier_revision']:
        raise ValueError('reverification requires a distinct verifier revision')
    if not isinstance(request['producer_result_sha256'], str) or re.fullmatch('[0-9a-f]{64}', request['producer_result_sha256']) is None:
        raise ValueError('reverification requires an immutable producer result digest')


def inspect_sources(request, output):
    validate_request(request)
    path = output / 'Request.json'
    path.write_text(json.dumps(request), encoding='utf-8')
    results = []
    for name in ('producer', 'verifier'):
        root = Path(request[name + '_root']).resolve(strict=True)
        result = subprocess.run([sys.executable, '-I', '-B', str(Path(__file__).with_name('ReverifyInspect.py')), str(path), str(root), request[name + '_revision']],
                                cwd=output, capture_output=True, timeout=180, check=True)
        (output / (name + '.json')).write_bytes(result.stdout)
        results.append(json.loads(result.stdout))
    before, after = results
    if before['binding'] != after['binding'] or before['producer_source_pins'] != after['producer_source_pins']:
        raise ValueError('reverification changed the producer binding')
    if [row['original'] for row in before['inspections']] != [row['original'] for row in after['inspections']]:
        raise ValueError('reverification changed original checkpoint evidence')
    old_pins = {row['path']: row for row in before['source_pins']}
    new_pins = {row['path']: row for row in after['source_pins']}
    if old_pins.keys() != new_pins.keys():
        raise ValueError('reverification cannot change the producer source roster')
    changes = [name for name in old_pins if old_pins[name] != new_pins[name]]
    if not changes or any(not (name.startswith('re/automation/CaptureTools/Catalogue/SolidWorks/Check') and name.endswith('.py')) and name != 're/automation/CaptureTools/Catalogue/SolidWorks/VerifySolid.py' for name in changes):
        raise ValueError('reverification changes exceed the canonical verifier boundary')
    after['verifier_changes'] = changes
    if not any(row.get('native_rejection') for row in before['reports'].values()):
        raise ValueError('reverification requires an original rejected case')
    return before, after
