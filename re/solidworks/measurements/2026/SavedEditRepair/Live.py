import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[5]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 're/automation'), str(ROOT / 're/tooling/sw2026')]


def author_phase(request, response):
    import ObserveEncoderRoundTrip as oracle
    oracle.CASES = {
        'Triangle': (((-.011, -.007), (.019, -.005), (-.003, .023)), .006487, .014263),
        'Notched': (((-.017, -.009), (.023, -.009), (.023, .016), (.007, .016), (.007, .003), (-.004, .003), (-.004, .016), (-.017, .016)), .008357, .021941),
    }
    return oracle.phase(ROOT, json.loads(request.read_bytes()), response)


def main():
    import winreg
    import NativeAcceptance.VerifyBatch as verification
    parser = argparse.ArgumentParser()
    parser.add_argument('--corpus', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    author = output / 'Author'
    author.mkdir()
    with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r'SldWorks.Application\CLSID') as key:
        clsid = winreg.QueryValue(key, None)
    with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, 'CLSID\\' + clsid + r'\LocalServer32') as key:
        executable = Path(winreg.QueryValue(key, None))
    request = {'role': 'Author', 'operation': 'author', 'executable': str(executable), 'executable_sha256': hashlib.sha256(executable.read_bytes()).hexdigest(), 'template': r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2026\templates\Part.prtdot'}
    request_path = author / 'Request.json'
    request_path.write_text(json.dumps(request), encoding='utf-8')
    with (author / 'Worker.log').open('wb') as log:
        result = subprocess.run([sys.executable, '-X', 'utf8', '-u', str(Path(__file__).resolve()), '--author-phase', str(request_path), str(author / 'Record.json')], stdout=log, stderr=subprocess.STDOUT, timeout=300)
    assert result.returncode == 0, (author / 'Worker.log').read_text(encoding='utf-8')
    print('held-out triangle and notched controls authored', flush=True)
    paths = []
    sources = output / 'Sources'
    sources.mkdir()
    for number in range(1, 11):
        with tarfile.open(args.corpus / f'Run{number:02}.tar.xz') as bundle:
            for case in (2, 4):
                path = sources / f'Run{number:02}Case{case:02}.SLDPRT'
                path.write_bytes(bundle.extractfile(f'Run{number:02}/NativeInputs/Case{case:02}/edit-0.SLDPRT').read())
                paths.append(path)
    paths.extend(sorted(author.glob('*.SLDPRT')))
    original = verification.MeasureFile
    serial = 0
    def retain(*args, **kwargs):
        nonlocal serial
        serial += 1
        target = output / 'NativeInputs' / f'Case{serial:03}'
        with closing(original(*args, **kwargs)) as generator:
            work, result = next(generator)
            try:
                yield work, result
            finally:
                target.mkdir(parents=True)
                for path in work.iterdir():
                    if path.is_file() and (path.suffix.lower() == '.sldprt' or path.name in ('request.json', 'response.json')):
                        shutil.copyfile(path, target / path.name)
                print(json.dumps({'native_process': target.name, 'status': result.get('status')}), flush=True)
    verification.MeasureFile = retain
    samples = [{'path': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'load': path.read_bytes} for path in paths]
    reports = []
    try:
        for offset in range(0, len(samples), 4):
            batch = output / f'Batch{offset // 4 + 1:02}'
            batch.mkdir()
            report = verification.VerifyBatch(ROOT, 'solidworks', samples[offset:offset + 4], batch / 'NativeVerification.json', local_only=True)
            reports.append(report)
            print(json.dumps({'batch': batch.name, **{key: report.get(key) for key in ('status', 'full_semantics_verified', 'controls_healthy', 'sources_unchanged', 'error')}}), flush=True)
            if report['status'] != 'passed':
                break
    finally:
        verification.MeasureFile = original
    passed = len(reports) == 6 and all(report['status'] == 'passed' for report in reports)
    summary = {'status': 'passed' if passed else 'failed', 'batches': len(reports), 'cases': sum(len(report['cases']) for report in reports), 'reports': reports}
    (output / 'Summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    return 0 if passed else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--author-phase']:
        raise SystemExit(author_phase(Path(sys.argv[2]), Path(sys.argv[3])))
    raise SystemExit(main())
