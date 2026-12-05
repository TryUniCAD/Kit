# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from ResourceOccupancy import closed_attempt_receipt, stored_record
from CaptureTools.Catalogue.SolidWorks.SolidRecovery import ORACLE_BUSY, ORACLE_BUSY_REASON


# pre-launch oracle contention remains historical work without using a native failure allowance
def solid_counted_attempts(ledger, row, spec):
    if spec["kind"] not in ("capture.catalogue.solidworks", "capture.catalogue.solidworks.batch") or len(spec["resources"]) != 1:
        return row["attempts"]
    resource = ledger.db.execute("SELECT capacity FROM resources WHERE name=?", (spec["resources"][0],)).fetchone()
    if resource is None or resource["capacity"] != 1:
        return row["attempts"]
    counted = row["attempts"]
    attempts = ledger.db.execute(
        "SELECT id,job_id,generation,number,fingerprint,started,ended,receipt FROM attempts "
        "WHERE job_id=? AND generation=? AND fingerprint=? AND outcome='waiting_application' "
        "AND ended IS NOT NULL AND number<=? ORDER BY number",
        (row["id"], row["generation"], row["fingerprint"], row["attempts"]),
    ).fetchall()
    for attempt in attempts:
        receipt = closed_attempt_receipt(ledger.objects, attempt)
        if receipt["outcome"] != "waiting_application" or receipt["reason"] != ORACLE_BUSY_REASON or receipt["tool_version"] != spec["tool_version"] or receipt["rule_version"] != spec["rule_version"] or receipt["snapshot"]["definition_hash"] != row["definition_hash"]:
            continue
        result = stored_record(ledger.objects, receipt["result_sha256"])
        observed = result.get("receipt")
        if (
            result.get("session_version") == 1 and result.get("result") is None and result.get("error") is None
            and isinstance(observed, dict) and observed.get("receipt_version") == 1
            and observed.get("job_id") == row["id"] and observed.get("kind") == spec["kind"]
            and observed.get("attempt") == attempt["number"] and observed.get("exit_status") == ORACLE_BUSY
            and observed.get("signal") is None and observed.get("stop_reason") is None
            and observed.get("orphan") is False
        ):
            counted -= 1
    return counted
