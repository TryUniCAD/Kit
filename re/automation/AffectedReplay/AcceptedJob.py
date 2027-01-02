import json
from contextlib import closing
from pathlib import Path
import sqlite3

from InferenceGrid.Authoring.ReplayRetained import Object
from Records import digest, specification


def JobRow(store, expected):
    store = Path(store).resolve(strict=True)
    path = store / 'ledger.sqlite3'
    if path.resolve(strict=True) != path:
        raise ValueError('redirected controller ledger')
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
        db.row_factory = sqlite3.Row
        row = db.execute('SELECT * FROM jobs WHERE id=?',(expected['id'],)).fetchone()
    if row is None:
        raise ValueError('missing retained controller job')
    row = dict(row)
    if any(row[key] != expected[key] for key in ('generation','fingerprint','receipt','result')):
        raise ValueError('retained job changed since the campaign snapshot')
    spec = specification(json.loads(row['definition']))
    if digest(spec) != row['definition_hash']:
        raise ValueError('retained job definition hash differs')
    return row, spec


def AcceptedJob(store, expected):
    row, spec = JobRow(store, expected)
    if row['state'] != 'completed':
        raise ValueError('retained capture must be completed')
    receipt = json.loads(Object(Path(store), row['receipt']))
    result = json.loads(Object(Path(store), row['result']))
    snapshot = json.loads(row['snapshot'])
    if (receipt['job_id'] != row['id'] or receipt['generation'] != row['generation']
            or receipt['fingerprint'] != row['fingerprint']
            or receipt['fingerprint'] != digest(snapshot) or receipt['snapshot'] != snapshot
            or snapshot['definition_hash'] != row['definition_hash']
            or receipt['outcome'] != 'completed' or receipt['result_sha256'] != row['result']
            or result['result']['outcome'] != 'completed' or result['receipt']['job_id'] != row['id']):
        raise ValueError('retained accepted receipt binding differs')
    return row, spec, result
