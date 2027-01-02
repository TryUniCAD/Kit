import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
from time import perf_counter
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 're/automation'))

from ReaderSources import reader_sources
from ReaderEvidence import reader_evidence


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sdk', required=True, type=Path)
    parser.add_argument('--mode', required=True, choices=('before', 'after'))
    args = parser.parse_args()
    sdk = args.sdk.resolve(strict=True)
    sys.path.insert(0, str(sdk / 'src'))
    report = dict(mode=args.mode, sdk=str(sdk), fingerprint={}, samples=[],
                  limits=['local retained source benchmark only', 'no native application execution',
                          'first read includes imports and later reads use the same process'])
    for application in ('solidworks', 'fusion'):
        samples = []
        for _ in range(5):
            started = perf_counter()
            if args.mode == 'before':
                sources = {str(path.relative_to(sdk)):hashlib.sha256(path.read_bytes()).hexdigest()
                           for path in sorted((sdk/'src').rglob('*.py'))}
            else:
                sources = reader_sources(sdk, application)
            samples.append(perf_counter()-started)
        report['fingerprint'][application] = dict(files=len(sources), seconds=samples, median_seconds=median(samples))
    for application, suffix, format_id in (('solidworks','SLDPRT','solidworks.sldprt'), ('fusion','f3d','fusion.f3d')):
        source = next((ROOT/'re/automation/PairedCaptures/P01').glob(application+'-*/P01-'+application+'-baseline-a.'+suffix))
        content = source.read_bytes()
        entry = dict(application=application, source=str(source.relative_to(ROOT)), source_sha256=hashlib.sha256(content).hexdigest(), runs=[])
        for _ in range(3):
            started = perf_counter()
            if args.mode == 'before':
                from convert import open_document
                document = open_document(content, source_format=format_id, strict=application=='solidworks', include_brep=False, include_tessellation=False)
            else:
                from InferenceGrid.Authoring.ReadCaptured import ReadCaptured
                document = ReadCaptured(content, source_format=format_id, strict=application=='solidworks', include_brep=False, include_tessellation=False)
            neutral = document.to_json(indent=None)
            decoded = perf_counter()
            evidence = reader_evidence(json.loads(neutral))
            entry['runs'].append(dict(decode_seconds=decoded-started, comparison_seconds=perf_counter()-decoded,
                                      neutral_sha256=hashlib.sha256(neutral.encode()).hexdigest(), counts=evidence['counts']))
        report['samples'].append(entry)
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
