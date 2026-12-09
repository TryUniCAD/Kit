# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
import json
from pathlib import Path
from time import time

from FailureRecovery.CaptureSeal import PrepareCaptureSeal, PublishCaptureSeal
from FailureRecovery.Fingerprints import SourceFingerprint
from FailureRecovery.Store import RecoveryStore
from Records import canonical, digest, read_record


def AddCommands(commands):
    commands.add_parser("failure-status")
    replay = commands.add_parser("failure-replay")
    replay.add_argument("--job")
    replay.add_argument("--cluster", required=True)
    replay.add_argument("--retry-receipt")
    handled = commands.add_parser("failure-handled")
    handled.add_argument("--cluster", required=True)


def Dispatch(ledger, args):
    if args.command == "failure-status":
        rows = ledger.db.execute(
            "SELECT c.*,COUNT(o.occurrence) occurrences,COUNT(DISTINCT o.input_sha256) unique_inputs,SUM(o.seconds) compute_seconds,SUM(o.saved_seconds) saved_seconds FROM failure_clusters c JOIN failure_occurrences o USING(cluster) GROUP BY c.cluster ORDER BY compute_seconds DESC,occurrences DESC"
        ).fetchall()
        return {
            "clusters": [
                {**dict(row), "signature": json.loads(row["signature"])} for row in rows
            ],
            "repair_provider": "not_configured",
            "native_retries": "bounded_by_existing_desktop_group_policy",
            "native_qualified_seals": ledger.db.execute(
                "SELECT COUNT(*) FROM native_capture_seals"
            ).fetchone()[0],
            "historically_decode_unresolved_inputs": ledger.db.execute(
                "SELECT COUNT(DISTINCT input_sha256) FROM failure_occurrences"
            ).fetchone()[0],
            "portable_complete_artifacts": 0,
            "complete": False,
        }
    if args.command == "failure-handled":
        changed = ledger.db.execute(
            "UPDATE failure_clusters SET state='handled' WHERE cluster=?",
            (args.cluster,),
        ).rowcount
        if not changed:
            raise ValueError("unknown failure cluster")
        return {
            "cluster": args.cluster,
            "state": "handled",
            "acceptance": "unchanged_unresolved",
        }
    cluster = ledger.db.execute(
        "SELECT * FROM failure_clusters WHERE cluster=?", (args.cluster,)
    ).fetchone()
    if cluster is None:
        raise ValueError("unknown failure cluster")
    occurrences = ledger.db.execute(
        "SELECT artifact FROM failure_occurrences WHERE cluster=?", (args.cluster,)
    ).fetchall()
    identities = set()
    for item in occurrences:
        ledger.objects.verify(item["artifact"])
        identities.add(
            json.loads(ledger.objects.path(item["artifact"]).read_bytes())[
                "identity"
            ].get("job")
        )
    if args.job is not None:
        if args.job not in identities:
            raise ValueError("selected decode job is not an occurrence of this cluster")
        identities = {args.job}
    selected = {}
    for identity in sorted(identities):
        row = ledger.db.execute(
            "SELECT definition FROM jobs WHERE id=? AND kind='catalogue.decode'",
            (identity,),
        ).fetchone()
        if row is None:
            raise ValueError("cluster occurrence lacks its catalogue decode job")
        job = json.loads(row["definition"])
        selected.setdefault(canonical(job["inputs"]["bundle"]), job)
    retry = getattr(args, "retry_receipt", None)
    if retry is not None and args.job is None:
        raise ValueError("a failed replay receipt requires the exact original decode job")
    ledger.db.execute("COMMIT")
    try:
        results = [
            QueueOne(ledger.objects.root, args.cluster, json.loads(cluster["signature"]), job,
                     owner=getattr(args, "owner", None), retry_receipt=retry)
            for job in selected.values()
        ]
    finally:
        ledger.db.execute("BEGIN")
    return {
        "cluster": args.cluster,
        "batches": results,
        "native_jobs_enqueued": 0,
        "repair_provider": "not_configured",
    }


def PriorReplay(db, request):
    previous = db.execute(
        "SELECT jobs FROM failure_replays WHERE request=?", (request,),
    ).fetchone()
    if previous is not None:
        return {"deduplicated": True, "jobs": json.loads(previous["jobs"]), "request": request}
    return None


def QueueOne(store, cluster, signature, original, *, owner=None, retry_receipt=None):
    from Ledger import Ledger
    from RecoveryFence import check_owner

    root = Path(__file__).resolve().parents[3]
    document = SourceFingerprint(root, "public_decode_document")
    revision = digest([document, SourceFingerprint(root, "research_evidence")])
    request = digest([cluster, original["inputs"]["bundle"], revision] if retry_receipt is None
                     else ["replay_lock_recovery", cluster, original["id"], retry_receipt])
    current = (
        revision
        if signature["stage"] == "research_evidence"
        else digest(document)
    )
    if retry_receipt is None and current == signature["validator_revision"]:
        return {
            "deduplicated": True,
            "jobs": [],
            "reason": "unchanged known failure; decoder/specification fix required",
            "request": request,
        }
    with RecoveryStore(store) as reader:
        if owner is not None:
            check_owner(reader.db, owner)
        previous = PriorReplay(reader.db, request)
        if previous is not None:
            return previous
        prior = FailedLockReplay(reader, cluster, original, retry_receipt, revision) if retry_receipt else None
        seal, evidence = PrepareCaptureSeal(reader, root, original)
        if prior is not None and seal != prior["seal"]:
            raise ValueError("recovery requires the failed replay's exact native capture seal")
    job = {
        **original,
        "id": "failure-replay:" + request,
        "tool_version": "failure-replay:" + revision,
        "max_attempts": 1,
    }
    with Ledger(store) as ledger:
        if owner is not None:
            check_owner(ledger.db, owner)
        previous = PriorReplay(ledger.db, request)
        if previous is not None:
            return previous
        saved = ledger.db.execute("SELECT definition FROM jobs WHERE id=?", (original["id"],)).fetchone()
        if saved is None or json.loads(saved["definition"]) != original:
            raise ValueError("original decode job changed before replay admission")
        if prior is not None:
            failed = ledger.db.execute("SELECT state,receipt,result FROM jobs WHERE id=?", (prior["id"],)).fetchone()
            if failed is None or tuple(failed) != ("failed", retry_receipt, prior["result"]):
                raise ValueError("failed replay receipt changed before recovery admission")
        PublishCaptureSeal(ledger, seal, evidence)
        result = ledger.submit(job)
        ledger.db.execute("INSERT INTO failure_replay_jobs VALUES (?,?)", (job["id"], seal))
        ledger.db.execute(
            "INSERT INTO failure_replays VALUES (?,?,?,?,?)",
            (request, cluster, revision, canonical([job["id"]]), time()),
        )
    return {
        "request": request,
        "jobs": [job["id"]],
        "seal": seal,
        "submission": result,
        "native_jobs_enqueued": 0,
        **({"recovered_failed_receipt": retry_receipt} if prior is not None else {}),
    }


def FailedLockReplay(reader, cluster, original, receipt, revision):
    row = reader.db.execute(
        "SELECT j.id,j.definition,j.result,m.seal FROM jobs j "
        "JOIN failure_replay_jobs m ON j.id=m.job WHERE j.receipt=? AND j.state='failed'", (receipt,),
    ).fetchone()
    if row is None:
        raise ValueError("retry receipt does not identify a failed sealed replay")
    request = row["id"].removeprefix("failure-replay:")
    replay = reader.db.execute(
        "SELECT cluster,revision FROM failure_replays WHERE request=?", (request,),
    ).fetchone()
    if (replay is None or replay["cluster"] != cluster or replay["revision"] == revision
            or request != digest([cluster, original["inputs"]["bundle"], replay["revision"]])
            or json.loads(row["definition"])["inputs"] != original["inputs"]):
        raise ValueError("failed replay does not bind this input and a changed recovery source")
    for pin in (receipt, row["result"]):
        reader.objects.verify(pin)
    prior = read_record(reader.objects.path(row["result"]))
    detail = prior.get("stderr_tail") or ""
    if not isinstance(detail, str) or not all(text in detail for text in
            ("FailureRecovery", "sqlite3.OperationalError: database is locked")):
        raise ValueError("failed replay has no recorded failure-recovery write-lock error")
    return row
