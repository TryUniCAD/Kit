import hashlib
import json
import math
from contextlib import closing
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[5]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 're/automation'), str(ROOT / 're'), str(ROOT / 're/tooling/sw2026')]

SOURCE = 're/solidworks/measurements/2026/AutomationSemantics/Acceptance703/Writer/reconstruction.SLDPRT'
DEPTHS = (2.37, 3.83, 5.29, 7.61, 11.47, 13.93, 17.89, 23.41, 31.67, 43.19)
OUTPUT = ROOT / '.rescratch/SerialTenAttempt03'


def write(path, value):
    raw = json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n'
    temporary = path.with_suffix(path.suffix + '.new')
    temporary.write_text(raw, encoding='utf-8')
    temporary.replace(path)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def progress(number, stage):
    event = {'run': number, 'stage': stage, 'time': time.time()}
    with (OUTPUT / 'Events.jsonl').open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(event, sort_keys=True) + '\n')
    print(json.dumps(event), flush=True)


def author_phase(request_path, response_path):
    import ObserveEncoderRoundTrip as oracle

    request = json.loads(request_path.read_bytes())
    points = tuple(tuple(point) for point in request['profile_m'])
    oracle.CASES = {'Run': (points, request['source_depth_mm'] / 1000, request['edited_depth_mm'] / 1000)}
    return oracle.phase(ROOT, request, response_path)


def author(directory, points, source_depth, edit_depth):
    import winreg

    with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r'SldWorks.Application\CLSID') as key:
        clsid = winreg.QueryValue(key, None)
    with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, 'CLSID\\' + clsid + r'\LocalServer32') as key:
        executable = Path(winreg.QueryValue(key, None)).resolve()
    request = {
        'role': 'Author', 'operation': 'author', 'executable': str(executable),
        'executable_sha256': digest(executable),
        'template': r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2026\templates\Part.prtdot',
        'profile_m': [[x / 1000, y / 1000] for x, y in points],
        'source_depth_mm': source_depth, 'edited_depth_mm': edit_depth,
        'wrapper_sha256': digest(Path(__file__)),
    }
    directory.mkdir()
    write(directory / 'Request.json', request)
    with (directory / 'Worker.log').open('wb') as log:
        result = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()), '--author-phase',
                                 str(directory / 'Request.json'), str(directory / 'Record.json')],
                                stdout=log, stderr=subprocess.STDOUT, timeout=240, check=False)
    record = json.loads((directory / 'Record.json').read_bytes())
    if result.returncode or not record['passed']:
        raise ValueError('native authoring failed: ' + str(record.get('error')))
    return record


def expected(points, depth):
    pairs = list(zip(points, points[1:] + points[:1]))
    weights = [a[0] * b[1] - b[0] * a[1] for a, b in pairs]
    area = math.fsum(weights) / 2
    center = [math.fsum((a[axis] + b[axis]) * weight for (a, b), weight in zip(pairs, weights)) / (6 * area) for axis in (0, 1)]
    return {'volume_mm3': abs(area) * depth, 'center_mm': [*center, depth / 2],
            'faces': len(points) + 2, 'edges': 3 * len(points), 'vertices': 2 * len(points)}


def verify_retaining(directory, samples):
    import NativeAcceptance.VerifyBatch as verification

    original = verification.MeasureFile
    retained = directory / 'NativeInputs'
    retained.mkdir()
    serial = 0

    def measure(*args, **kwargs):
        nonlocal serial
        serial += 1
        target = retained / f'Case{serial:02}'
        with closing(original(*args, **kwargs)) as generator:
            work, result = next(generator)
            try:
                yield work, result
            finally:
                target.mkdir()
                for path in work.iterdir():
                    if path.is_file() and (path.suffix.lower() == '.sldprt' or path.name in ('request.json', 'response.json')):
                        shutil.copyfile(path, target / path.name)

    verification.MeasureFile = measure
    try:
        return verification.VerifyBatch(ROOT, 'solidworks', samples, directory / 'NativeVerification.json', local_only=True)
    finally:
        verification.MeasureFile = original


def main():
    from convert import open_document
    from EncoderRoundTrip.Pipeline import run_round_trip
    from EncoderRoundTrip.Receipts import attach_receipt
    from EncoderRoundTrip.Solidworks import reconstruct
    from SolidworksReadClient import SolidworksReadClient

    OUTPUT.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    source = ROOT / SOURCE
    raw = source.read_bytes()
    blob = subprocess.check_output(['git', 'rev-parse', 'HEAD:' + SOURCE], cwd=ROOT, text=True).strip()
    manifest_path = OUTPUT / 'Corpus.json'
    write(manifest_path, {'manifest_version': 1, 'source_revision': revision, 'assets': [{
        'path': SOURCE, 'git_blob': blob, 'sha256': digest(source), 'size_bytes': len(raw),
        'kind': 'native', 'format': 'sldprt', 'prefix_hex': raw[:16].hex(),
        'producer': 'kit', 'capture_authorship': 'kit_generated', 'split': 'discovery'}]})
    document = open_document(raw, source_format='solidworks.sldprt', strict=True)
    document = reconstruct(document, str(OUTPUT / 'SourceShape.SLDPRT'))
    sketch, = document.sketches
    by_id = {entity.id: entity for entity in sketch.entities}
    loop, = sketch.closed_profile_entity_ids
    points = [(by_id[identity].geometry.start.x, by_id[identity].geometry.start.y) for identity in loop]
    source_depth = document.feature_timeline[0].definition.length.value
    summary = {'task': 'SolidWorksSerialTen', 'tested_revision': revision,
               'script_sha256': digest(Path(__file__)), 'source': SOURCE, 'source_sha256': digest(source),
               'source_producer': 'kit', 'requested_runs': 10, 'runs': [],
               'scope': 'Supported cold line-loop blind-boss generation, independent native-built controls, and native saved readback',
               'portable_complete': False, 'conversion_qualified': False,
               'sdk_publication': 'not_requested; generic measurement receipts retain pending qualification'}
    write(OUTPUT / 'Summary.json', summary)
    with SolidworksReadClient(ROOT, manifest=manifest_path) as reader:
        summary['reader'] = reader.ready
        for number, depth in enumerate(DEPTHS, 1):
            started = time.monotonic()
            directory = OUTPUT / f'Run{number:02}'
            directory.mkdir()
            row = {'run': number, 'edited_depth_mm': depth, 'status': 'running'}
            summary['runs'].append(row)
            write(OUTPUT / 'Summary.json', summary)
            try:
                progress(number, 'resident_decode')
                row['decode'] = reader.decode([SOURCE], directory / 'Decoded', batch=False)
                row['reader_pid'] = reader.reader_pid
                progress(number, 'native_authoring')
                row['author'] = author(directory / 'Author', points, source_depth, depth)
                progress(number, 'writer_generation')
                generated = run_round_trip(ROOT, source, directory / 'Writer', 'solidworks', {'dimension': 'depth', 'value_mm': depth})
                row['writer_status'] = generated['status']
                if generated['status'] != 'awaiting_native':
                    raise ValueError('writer did not generate both candidates: ' + str(generated))
                paths = [directory / 'Author/RunSource.SLDPRT', directory / 'Author/RunEditedControl.SLDPRT',
                         directory / 'Writer/reconstruction.SLDPRT', directory / 'Writer/edited.SLDPRT']
                samples = [{'path': str(path.relative_to(ROOT)), 'sha256': digest(path), 'load': path.read_bytes} for path in paths]
                progress(number, 'native_verification')
                native = verify_retaining(directory, samples)
                row['native_status'] = native['status']
                row['controls_healthy'] = native.get('controls_healthy', False)
                row['full_semantics_verified'] = native['full_semantics_verified']
                evidence = directory / native['evidence_directory']
                independent = []
                for index, value in enumerate((source_depth, depth, source_depth, depth)):
                    observation = json.loads((evidence / f'case-{index}-measurement.json').read_bytes())
                    body, = observation['rebuilt']['bodies']
                    prediction = expected(points, value)
                    assert math.isclose(body['volume_mm3'], prediction['volume_mm3'], rel_tol=1e-9, abs_tol=1e-6)
                    assert all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6) for a, b in zip(body['center_mm'], prediction['center_mm']))
                    assert all(body[name] == prediction[name] for name in ('faces', 'edges', 'vertices'))
                    independent.append({'case': index, 'expected': prediction, 'measured': {key: body[key] for key in prediction}})
                    if index >= 2:
                        role = ('reconstruction', 'edited')[index - 2]
                        receipt = {'schema': 1, **{key: generated[key] for key in ('application', 'run_fingerprint', 'source_sha256', 'sdk_revision')},
                                   'role': role, 'candidate_sha256': generated['candidate_sha256'][role], 'candidate': observation,
                                   'controls': {name: json.loads((evidence / f'control-{name}.json').read_bytes()) for name in ('before', 'after')}}
                        receipt_path = directory / f'{role}-measurement-receipt.json'
                        write(receipt_path, receipt)
                        write(directory / 'Writer' / f'{role}-attachment.json', attach_receipt(directory / 'Writer', role, receipt_path))
                write(directory / 'IndependentChecks.json', independent)
                row['case_verdicts'] = [{'path': case['path'], 'status': case['status'],
                                        'measurement_status': case['measurement_status'],
                                        'full_semantics_verified': case['full_semantics_verified'],
                                        'semantic_gap_count': case.get('semantic_gap_count')} for case in native['cases']]
                row['status'] = 'native_passed' if native['status'] == 'passed' else 'failed'
                if native['status'] != 'passed':
                    row['error'] = 'Native verification retained failed or unavailable checks; inspect complete evidence'
                row['edit_save_reopen_cycles'] = sum(len(json.loads((evidence / f'case-{index}-detail.json').read_bytes()).get('edits', [])) for index in range(4))
                row['measurement_build'] = native['controls']['before']
            except Exception as error:
                row.update(status='failed', error=f'{type(error).__name__}: {error}')
            row['elapsed_seconds'] = time.monotonic() - started
            write(directory / 'Result.json', row)
            write(OUTPUT / 'Summary.json', summary)
            progress(number, row['status'])
            if row['status'] == 'failed' and not row.get('controls_healthy', False):
                break
        summary['reader_requests'] = reader.requests
    summary['reader_exit_code'] = reader.returncode
    summary['completed_runs'] = len(summary['runs'])
    summary['passed_runs'] = sum(row['status'] == 'native_passed' for row in summary['runs'])
    write(OUTPUT / 'Summary.json', summary)
    return 0 if summary['passed_runs'] == 10 else 1


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--author-phase':
        raise SystemExit(author_phase(Path(sys.argv[2]), Path(sys.argv[3])))
    raise SystemExit(main())
