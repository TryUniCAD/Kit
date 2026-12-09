from pathlib import Path
import sqlite3
import json
import hashlib


def read(path):
    raw=Path(path).read_bytes()
    if len(raw)>16*1024*1024:raise ValueError('supervisor recovery metadata exceeds its bound')
    return json.loads(raw)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def withdrawal(directory):
    store = directory / 'Catalogue/Store'
    rows = []
    with sqlite3.connect((store/'ledger.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
        for job, reason, receipt, resource, available in db.execute(
            "SELECT j.id,j.reason,j.receipt,r.resource,a.available FROM jobs j JOIN job_resources r ON r.job_id=j.id "
            "JOIN resources a ON a.name=r.resource WHERE j.state='waiting_application' AND j.kind LIKE 'capture.%'"):
            verified = False
            if receipt:
                path=store/'objects'/receipt[:2]/receipt
                if path.is_file() and digest(path.read_bytes())==receipt:
                    value=read(path)
                    verified=value.get('job_id')==job and value.get('outcome')=='expired'
            rows.append({'job':job,'reason':reason,'receipt':receipt,'resource':resource,
                         'withdrawn':not bool(available),'verified_expired_lease':verified})
    return rows


def admit_recovery(directory, previous):
    if not previous or previous.get('quarantined_native_chunk'):
        raise ValueError('supervisor recovery requires a nonquarantined settled predecessor')
    rows=[row for row in withdrawal(directory) if row['withdrawn'] and row['verified_expired_lease']]
    if not rows:
        raise ValueError('supervisor recovery requires an authenticated expired lease and withdrawn native resource')
    receipt=directory/f"CatalogueChunk{previous['chunk']:06}Receipt.json"
    return {'predecessor_chunk':previous['chunk'],'predecessor_receipt_sha256':digest(receipt.read_bytes()),'withdrawal':rows}


def pending_recovery(directory, admission):
    recovery=admission.get('supervisor_recovery')
    if not recovery:
        return False
    predecessor=directory/f"CatalogueChunk{recovery['predecessor_chunk']:06}Receipt.json"
    if digest(predecessor.read_bytes())!=recovery['predecessor_receipt_sha256']:
        raise ValueError('supervisor recovery predecessor changed')
    failed_bootstraps=0
    for path in directory.glob('CatalogueChunk*Receipt.json'):
        row=read(path)
        if row.get('chunk',0)>recovery['predecessor_chunk'] and row.get('supervisor_overlay_admission')==admission['admission_sha256']:
            return False
        failed_bootstraps+=row.get('supervisor_overlay_bootstrap_failed')==admission['admission_sha256']
    if failed_bootstraps>=3:
        return False
    with sqlite3.connect((directory/'Catalogue/Store/ledger.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
        return db.execute("SELECT 1 FROM jobs WHERE kind LIKE 'capture.%' AND state IN ('queued','running','waiting_application') LIMIT 1").fetchone() is not None
