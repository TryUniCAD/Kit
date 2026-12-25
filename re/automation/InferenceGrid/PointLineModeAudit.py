"""Survey inline point-line scalar fields in pinned research-reader outputs."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from

from convert.adapters.solidworks.Container.Container import SldprtArchive

HEADER = bytes.fromhex('ffff01000d00') + b'sgPntLineDist'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def audit(root, pipeline):
    index = json.loads((pipeline / 'Documents.json').read_text(encoding='utf-8'))
    rows, skipped = [], []
    for name, metadata in sorted(index['documents'].items()):
        if not name.lower().endswith('.sldprt'):
            continue
        try:
            source = (root / name).resolve()
            output = (pipeline / metadata['directory']).resolve()
            source.relative_to(root.resolve())
            output.relative_to(pipeline.resolve())
            receipt = output / 'receipt.json'
            document = output / 'document.json'
            if digest(receipt) != metadata['sha256']['receipt.json'] or digest(document) != metadata['sha256']['document.json']:
                raise ValueError('reader output hash mismatch')
            report = json.loads(receipt.read_bytes())
            if report['source']['path'] != name or digest(source) != report['source']['sha256']:
                raise ValueError('source pin mismatch')
            stream = SldprtArchive.open(source).require('Contents/Config-0-ResolvedFeatures')
        except (OSError, KeyError, ValueError, RuntimeError) as error:
            skipped.append({'source': name, 'reason': str(error)})
            continue
        pos = 0
        while True:
            pos = stream.find(HEADER, pos)
            if pos < 0:
                break
            start = pos + len(HEADER)
            if start + 12 > len(stream):
                break
            scalar = start + 12 + 2 * stream[start + 11] + 22
            if scalar + 77 <= len(stream) and stream[scalar - 6:scalar] == bytes.fromhex('fffeff000000'):
                mode = unpack_from('<I', stream, scalar + 31)[0]
                first = list(unpack_from('<HH', stream, scalar + 43))
                rows.append({'source': name, 'source_sha256': report['source']['sha256'],
                             'stream_sha256': sha256(stream).hexdigest(), 'scalar_offset': scalar,
                             'mode_word': mode, 'value_m': unpack_from('<d', stream, scalar)[0],
                             'operands': [first, list(unpack_from('<HH', stream, scalar + 55))]})
            pos += len(HEADER)
    return {'version': 1, 'source_index_sha256': digest(pipeline / 'Documents.json'),
            'mode_counts': dict(sorted(Counter(str(row['mode_word']) for row in rows).items())),
            'declarations': rows, 'skipped': skipped,
            'qualification': 'field association is unverified; counts do not establish diameter semantics'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--pipeline', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.root, args.pipeline)
    with args.output.open('x', encoding='utf-8', newline='\n') as output:
        json.dump(result, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write('\n')
    print('declarations', len(result['declarations']), 'skipped', len(result['skipped']), 'counts', result['mode_counts'])


if __name__ == '__main__':
    main()
