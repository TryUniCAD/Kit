# SPDX-License-Identifier: MIT
from hashlib import sha256
from pathlib import Path
import json

import sys
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from Corpus import git
from InferenceGrid.Authoring.PackNative import PackNative
from InferenceGrid.Authoring.ReverifySources import inspect_sources, validate_request
from Ledger import Ledger
from Records import digest, read_record
from Sessions import write_private


def import_capture(request_path, directory):
    directory = Path(directory).resolve()
    request_path = Path(request_path).resolve(strict=True)
    request = read_record(request_path)
    validate_request(request)
    original = Path(request['original_run']).resolve(strict=True)
    roots = [Path(request[key]).resolve(strict=True) for key in ('producer_root', 'verifier_root')]
    if any(directory.is_relative_to(root) or root.is_relative_to(directory) for root in [original, *roots]):
        raise ValueError('reverification output must be separate from source and original run')
    source_root = Path(__file__).resolve().parents[4]
    revision = git(source_root, 'rev-parse', 'HEAD').decode().strip()
    for name in ('ImportCaptured.py', 'ReverifyInspect.py', 'ReverifySources.py'):
        relative = 're/automation/InferenceGrid/Authoring/' + name
        if (source_root / relative).read_bytes() != git(source_root, 'show', revision + ':' + relative):
            raise ValueError('import implementation differs from its recorded revision')
    subprocess.run(['git', 'diff', '--exit-code', revision, '--', 're/automation', 'src'], cwd=source_root, stdout=subprocess.DEVNULL, check=True)
    directory.mkdir(mode=0o700)
    before, after = inspect_sources(request, directory)
    work = directory / 'work'
    work.mkdir(mode=0o700)
    bundles, cases, artifacts = {}, {}, {}
    for index, (case_hash, report) in enumerate(sorted(after['reports'].items())):
        if report.get('native_rejection') is not None or digest(report['case']) != case_hash:
            raise ValueError('reverification lacks a qualified report')
        bundle, manifest = PackNative(work, report, f'Samples{index}.zip')
        role = f'bundle.{index}'
        bundles[role] = manifest
        cases['solidworks:' + case_hash[:16]] = {'case': report['case'], 'bundle_artifact': role,
                                                'archives': manifest, 'native_verified': True}
        artifacts[role] = {'path': bundle.name, 'sha256': sha256(bundle.read_bytes()).hexdigest(), 'size_bytes': bundle.stat().st_size}
    original_key = request['producer_result_sha256']
    original_content = (original / f'Store/objects/{original_key[:2]}/{original_key}').read_bytes()
    if sha256(original_content).hexdigest() != original_key:
        raise ValueError('producer artifact changed before supplemental publication')
    (work / 'ProducerAccepted.json').write_bytes(original_content)
    artifacts['producer.accepted'] = {'path': 'ProducerAccepted.json', 'sha256': original_key, 'size_bytes': len(original_content)}
    evidence = {'schema': 1, 'request': request, 'producer': before, 'verifier': after,
                'native_recaptured': False, 'original_receipts_rewritten': False, 'portable_complete': False}
    write_private(work / 'Reverification.json', evidence)
    content = (work / 'Reverification.json').read_bytes()
    artifacts['reverification'] = {'path': 'Reverification.json', 'sha256': sha256(content).hexdigest(), 'size_bytes': len(content)}

    capture_id = 'catalogue-reverify:' + digest(request)
    binding = 'catalogue-reverify-request:' + digest(request)
    common = {'tool_version': revision, 'rule_version': 'catalogue-reverification@1'}
    job = {**common, 'id': capture_id, 'kind': 'capture.catalogue.solidworks.reverified', 'inputs': {'request': binding},
           'options': {'producer_revision': request['producer_revision'], 'verifier_revision': request['verifier_revision']},
           'timeout_seconds': 600, 'lease_seconds': 600, 'max_attempts': 1}
    decodes = []
    for identity, case in cases.items():
        decodes.append({**common, 'id': 'catalogue-decode:' + digest([capture_id, identity]), 'kind': 'catalogue.decode',
                        'depends_on': [capture_id], 'inputs': {'native.accepted': {'dependency': capture_id},
                        'bundle': {'dependency': capture_id, 'artifact': case['bundle_artifact']}}, 'options': {'application': 'solidworks'}})
    with Ledger(directory / 'Store', create=True) as state:
        state.bind(binding, directory / 'Request.json')
        state.submit_many([job, *decodes])
        claim = state.claim('catalogue-reverification')
        if claim['job']['id'] != capture_id:
            raise ValueError('controller claimed an unexpected reverification job')
        result = {'session_version': 1, 'result': {'outcome': 'completed', 'reason': 'reverified original captured files under a separately pinned verifier',
                  'records': {'application': 'solidworks', 'cases': cases, 'bundles': bundles,
                  'source_pins': before['source_pins'], 'producer_execution': before['producer_execution'],
                  'verifier_source_pins': after['source_pins'], 'producer_revision': request['producer_revision'],
                  'verifier_revision': request['verifier_revision'], 'reverification_sha256': artifacts['reverification']['sha256'],
                  'native_recaptured': False, 'portable_complete': False}, 'artifacts': artifacts}}
        result_path = directory / 'result.json'
        write_private(result_path, result)
        state.finish(capture_id, claim['lease_token'], 'completed', result_path, 'source bound captured native reverification', work)
        accepted = state.status(capture_id)['jobs'][0]
        if accepted['state'] != 'completed':
            raise ValueError('controller did not accept the supplemental capture')
        result = {'schema': 1, 'capture': accepted, 'decode_jobs': [job['id'] for job in decodes],
                  'qualified_cases': len(cases), 'native_archives': sum(map(len, bundles.values())),
                  'original_run': str(original), 'native_recaptured': False, 'portable_complete': False}
    from InferenceGrid.Authoring.AuthorConfig import AuthorConfig
    config, _ = AuthorConfig(directory, Path(__file__).resolve().parents[4], 4, None, None)
    result['decoder_config'] = str(config)
    write_private(directory / 'ImportResult.json', result)
    return result


if __name__ == '__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser(description='Reverify captured SOLIDWORKS checkpoints into a fresh controller store', allow_abbrev=False)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(import_capture(args.request, args.output), sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
        print(json.dumps({'status': 'refused', 'error': str(error), 'portable_complete': False}), file=sys.stderr)
        raise SystemExit(1)
