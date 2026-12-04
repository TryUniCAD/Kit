import argparse
import hashlib
import json
from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[5]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 're/automation')]

from convert import open_document
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartitionStream
from NativeAcceptance.Assessment import AssessChecks
from NativeAcceptance.CompareDocument import CompareDocument


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--corpus', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    retained = []
    for number in range(1, 11):
        name = f'Run{number:02}'
        archive = args.corpus / (name + '.tar.xz')
        manifest = json.loads((args.corpus / (name + 'Manifest.json')).read_bytes())
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == manifest['archive_sha256']
        with tarfile.open(archive) as bundle:
            files = {item.name.removeprefix(name + '/'): bundle.extractfile(item).read() for item in bundle.getmembers()}
        assert set(files) == set(manifest['files'])
        assert all(hashlib.sha256(raw).hexdigest() == manifest['files'][key]['sha256'] for key, raw in files.items())
        prefix = next(key.rsplit('/', 1)[0] for key in files if key.endswith('/case-0-measurement.json'))
        for case in range(4):
            for edited in (False, True):
                serial = case * 2 + 2
                key = f'NativeInputs/Case{serial:02}/' + ('edit-0.SLDPRT' if edited else 'source.SLDPRT')
                measurement = json.loads(files[prefix + f'/case-{case}' + ('-edit-0-reopened.json' if edited else '-measurement.json')])
                raw = files[key]
                document = open_document(raw, source_format='solidworks.sldprt', strict=True, include_brep=True, include_tessellation=False)
                checks = CompareDocument(document, measurement['rebuilt'], 'solidworks')
                result = AssessChecks(checks)
                rows.append({'run': number, 'case': case, 'edited': edited, 'source_sha256': hashlib.sha256(raw).hexdigest(), **result, 'checks': checks})
                if edited and case < 2:
                    retained.append((raw, measurement['rebuilt']))
        print(json.dumps({'run': number, 'passed': sum(row['status'] == 'passed' for row in rows), 'compared': len(rows)}), flush=True)
    rejected = []
    for index, (raw, _) in enumerate(retained):
        host = SldprtArchive.from_bytes(raw)
        other = SldprtArchive.from_bytes(retained[(index + 3) % len(retained)][0])
        changed = BuildSldprt({**host.streams, KPartitionStream: other.require(KPartitionStream)}, FileId=host.file_id, FormatVersion=host.format_version, Template=raw)
        document = open_document(changed, source_format='solidworks.sldprt', strict=True, include_brep=True, include_tessellation=False)
        refused = all(body.topology.volume is None for body in document.bodies)
        rejected.append({'case': index, 'stale_partition_rejected': refused})
    report = {'comparisons': rows, 'passed': sum(row['status'] == 'passed' for row in rows), 'total': len(rows), 'substitutions': rejected, 'offline_only': True, 'native_application_started': False}
    (args.output / 'Replay.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return 0 if report['passed'] == 80 and all(row['stale_partition_rejected'] for row in rejected) else 1


if __name__ == '__main__':
    raise SystemExit(main())
