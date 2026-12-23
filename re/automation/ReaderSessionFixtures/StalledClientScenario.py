import json
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from SolidworksReadClient import SolidworksReadClient


root = Path(sys.argv[1]) / 'StalledReader'
script = root / 're/automation/SolidworksReader.py'
script.parent.mkdir(parents=True)
script.write_text("import json, os, time\nprint(json.dumps({'status': 'ready', 'protocol': 1, 'reader_initializations': 1, 'pid': os.getpid()}), flush=True)\ntime.sleep(300)\n", encoding='utf-8')
client = SolidworksReadClient(root, timeout=5)
try:
    with client:
        pid = client.reader_pid
        client.timeout = 0.5
        started = perf_counter()
        client.decode(['x' * (2 * 1024 * 1024)], root / 'Output')
except TimeoutError as error:
    assert 'request deadline expired' in str(error)
else:
    raise AssertionError('stalled input pipe did not time out')
elapsed = perf_counter() - started
assert client.process is None and client.executor is None
assert client.returncode is not None and client.returncode != 0
assert elapsed < 10
print(json.dumps({'pid': pid, 'elapsed_seconds': elapsed, 'exit': client.returncode, 'parent_cleanup': client.process is None}))
