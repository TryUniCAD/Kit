import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import time
import sys
from compression import zstd
parser = argparse.ArgumentParser(description='Verify the offline replay package without extracting or launching CAD')
parser.add_argument('--package', type=Path, default=Path(__file__).resolve().parent)
args = parser.parse_args()
started = time.perf_counter()
package = args.package.resolve()
index = json.loads((package / 'Archive.json').read_text())
selection = json.loads((package / 'Selection.json').read_text())
expected = {entry['path']: entry for entry in index['members']}
if not len(expected) == len(index['members']) == 166:
    raise ValueError('Package integrity check failed at verification step 17')
if not sum((entry['size_bytes'] for entry in expected.values())) <= 1024 * 1024 * 1024:
    raise ValueError('Package integrity check failed at verification step 18')
archive = package / 'DecodedDocuments.tar.zst'
if not archive.stat().st_size == index['size_bytes']:
    raise ValueError('Package integrity check failed at verification step 20')
if not hashlib.sha256(archive.read_bytes()).hexdigest() == index['sha256']:
    raise ValueError('Package integrity check failed at verification step 21')
selected = [entry for fmt in ('solidworks', 'fusion') for entry in selection[fmt]]
assets = {entry['path']: entry for entry in selected}
if not len(assets) == len(selected) == 79:
    raise ValueError('Package integrity check failed at verification step 23')
seen = set()
documents = {}
receipts = {}
sources = set()
with zstd.open(archive, 'rb') as compressed, tarfile.open(fileobj=compressed, mode='r|') as reader:
    for member in reader:
        if not (member.isfile() and member.name in expected and (member.name not in seen)):
            raise ValueError('Package integrity check failed at verification step 29')
        entry = expected[member.name]
        if not member.size == entry['size_bytes'] <= 64 * 1024 * 1024:
            raise ValueError('Package integrity check failed at verification step 31')
        stream = reader.extractfile(member)
        if not stream is not None:
            raise ValueError('Package integrity check failed at verification step 33')
        payload = stream.read(member.size + 1)
        if not len(payload) == member.size:
            raise ValueError('Package integrity check failed at verification step 35')
        if not hashlib.sha256(payload).hexdigest() == entry['sha256']:
            raise ValueError('Package integrity check failed at verification step 36')
        value = json.loads(payload)
        if member.name.endswith('/document.json'):
            if not value['$type'] == 'CadDocument':
                raise ValueError('Package integrity check failed at verification step 39')
            if not value['metadata']['kit.research_read_status'] == 'unqualified':
                raise ValueError('Package integrity check failed at verification step 40')
            documents[member.name.removesuffix('/document.json')] = entry['sha256']
        if member.name.endswith('/receipt.json'):
            identity = {key: value[key] for key in ('corpus_revision', 'manifest_sha256', 'sdk_revision', 'sdk_sources_sha256', 'tool_sources', 'python', 'options', 'receipt_version', 'source')}
            if not hashlib.sha256(json.dumps(identity, sort_keys=True, separators=(',', ':')).encode()).hexdigest() == value['fingerprint']:
                raise ValueError('Package integrity check failed at verification step 44')
            if not value['source'] == assets[value['source']['path']]:
                raise ValueError('Package integrity check failed at verification step 45')
            if value['source']['path'] in sources:
                raise ValueError('Duplicate selected source in package receipts')
            sources.add(value['source']['path'])
            if not value['sdk_revision'] == selection['sdk_revision']:
                raise ValueError('Package integrity check failed at verification step 46')
            if not value['corpus_revision'] == selection['corpus_revision']:
                raise ValueError('Package integrity check failed at verification step 47')
            if not value['options']['strict'] is True:
                raise ValueError('Package integrity check failed at verification step 48')
            if not not value['options'].get('allow_partial', False):
                raise ValueError('Package integrity check failed at verification step 49')
            receipts[member.name.removesuffix('/receipt.json')] = value['neutral_sha256']
        seen.add(member.name)
if not seen == set(expected):
    raise ValueError('Package integrity check failed at verification step 52')
if not len(documents) == len(receipts) == 79:
    raise ValueError('Package integrity check failed at verification step 53')
if not documents == receipts:
    raise ValueError('Package integrity check failed at verification step 54')
if not sources == set(assets):
    raise ValueError('Package receipts do not cover every selected source')
print(json.dumps({'status': 'package_integrity_passed', 'verification_tool_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'python': sys.version, 'members': len(seen), 'documents': len(documents), 'receipts': len(receipts), 'sources': len(sources), 'partial_fallback': 0, 'archive_sha256': index['sha256'], 'seconds': time.perf_counter() - started, 'native_acceptance': 'not established', 'portable_complete': False}, indent=2))
