import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from SolidworksReadClient import SolidworksReadClient


parser = argparse.ArgumentParser(allow_abbrev=False)
parser.add_argument('root', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--interrupt', action='store_true')
args = parser.parse_args()
asset = 're/solidworks/examples/.SLDPRT/example.SLDPRT'
client = SolidworksReadClient(args.root, timeout=60)
try:
    with client:
        ready = client.ready
        try:
            client.__enter__()
        except ValueError as error:
            assert 'already owns' in str(error)
        else:
            raise AssertionError('a second reader was started by the same client')
        if args.interrupt:
            raise RuntimeError('intentional decoder stop')
        first = client.decode([asset], args.output / 'First', batch=False)
        try:
            client.decode([asset], args.output / 'First', batch=False)
        except ValueError as error:
            assert 'output already exists' in str(error)
        else:
            raise AssertionError('occupied output was accepted')
        later = client.decode([asset], args.output / 'Later')
        assert first['neutral_sha256'] == later['assets'][0]['neutral_sha256']
        assert client.reader_pid == ready['pid'] and ready['reader_initializations'] == 1
except RuntimeError as error:
    if not args.interrupt or str(error) != 'intentional decoder stop':
        raise
assert client.returncode == 0 and client.process is None
assert client.requests == (0 if args.interrupt else 3)
print(json.dumps({'pid': client.reader_pid, 'reader_initializations': ready['reader_initializations'], 'requests': client.requests, 'exit': client.returncode, 'parent_cleanup': client.process is None}))
