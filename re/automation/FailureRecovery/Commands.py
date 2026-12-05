# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
import json
from pathlib import Path
from time import time

from FailureRecovery.CaptureSeal import SealCapture
from FailureRecovery.Fingerprints import SourceFingerprint
from Records import canonical, digest


def AddCommands(commands):
    commands.add_parser("failure-status")
    replay = commands.add_parser("failure-replay")
    replay.add_argument("--job")
    replay.add_argument("--cluster", required=True)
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
    results = [
        QueueOne(ledger, args.cluster, json.loads(cluster["signature"]), job)
        for job in selected.values()
    ]
    return {
        "cluster": args.cluster,
        "batches": results,
        "native_jobs_enqueued": 0,
        "repair_provider": "not_configured",
    }


def QueueOne(ledger, cluster, signature, original):
    root = Path(__file__).resolve().parents[3]
    revision = digest(
        [
            SourceFingerprint(root, stage)
            for stage in ("public_decode_document", "research_evidence")
        ]
    )
    request = digest([cluster, original["inputs"]["bundle"], revision])
    previous = ledger.db.execute(
        "SELECT jobs FROM failure_replays WHERE request=?", (request,)
    ).fetchone()
    if previous is not None:
        return {
            "deduplicated": True,
            "jobs": json.loads(previous["jobs"]),
            "request": request,
        }
    current = (
        revision
        if signature["stage"] == "research_evidence"
        else digest(SourceFingerprint(root, "public_decode_document"))
    )
    if current == signature["validator_revision"]:
        return {
            "deduplicated": True,
            "jobs": [],
            "reason": "unchanged known failure; decoder/specification fix required",
            "request": request,
        }
    seal = SealCapture(ledger, root, original)
    job = {
        **original,
        "id": "failure-replay:" + request,
        "tool_version": "failure-replay:" + revision,
        "max_attempts": 1,
    }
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
    }
