from pathlib import Path

from GapRepair.Groups import public_finding
from GapRepair.Run import candidate
from Investigator.Privacy import check_public, public_source, public_text
from Investigator.Storage import digest, read, record, reserve


class RepairLoop:
    def __init__(self, intake, spec, sources, evidence, stop):
        self.intake, self.spec, self.sources, self.evidence, self.stop = intake, spec, sources, evidence, stop
        self.directory = Path(spec["directory"]) / "RepairEvidence"
        self.requests = {}
        if intake:
            for entry in intake["pending"]:
                self.requests["repair-" + entry["request_sha256"][:24]] = entry

    def pending(self):
        rows = []
        for handle, entry in self.requests.items():
            request = read(Path(entry["request"]))
            rows.append({"repair_id": handle, "status": "needs_evidence", "finding": request["finding"],
                         "original_request_sha256": entry["request_sha256"]})
        return check_public({"requests": rows, "modules": self.intake["profile"]["modules"] if self.intake else [],
            "next": "inspect source and acquire deterministic corpus or authenticated loader evidence; then retry_repair with tool_receipt ids",
            "native_acceptance": "not_established"})

    def acquired(self, action, result):
        if not self.intake or action["tool"] not in {"read_source", "search_source", "failure_groups", "correlate",
                "stream_inventory", "loader_follow", "loader_field_summary", "loader_query", "wait_capture", "capture_status"}:
            return result
        if result.get("status") in {"tool_error", "capability_unavailable", "running", "launching", "ambiguous_span"}:
            return result
        value = check_public({"action": action, "result": result, "controller_revision": self.spec["controller_revision"],
                              "intake_sha256": digest(self.intake)})
        identity = digest(value)
        record(self.directory / "Receipts" / (identity + ".json"), value)
        return {**result, "tool_receipt": identity}

    def retry(self, repair_id, evidence_ids):
        if repair_id not in self.requests or not 2 <= len(set(evidence_ids)) <= 12:
            raise ValueError("retry requires an admitted repair and two to twelve distinct acquired receipts")
        entry = self.requests[repair_id]
        for name in ("request", "proposal", "group"):
            if digest(Path(entry[name]).read_bytes()) != entry[name + "_sha256"]:
                raise ValueError("original repair evidence changed")
        rows = []
        for identity in sorted(set(evidence_ids)):
            import re
            if not re.fullmatch("[0-9a-f]{64}", identity):
                raise ValueError("invalid acquired evidence identity")
            row = read(self.directory / "Receipts" / (identity + ".json"))
            if (digest(row) != identity or row["controller_revision"] != self.spec["controller_revision"]
                    or row["intake_sha256"] != digest(self.intake)):
                raise ValueError("acquired evidence is stale or changed")
            rows.append(check_public(row))
        tools = {row["action"]["tool"] for row in rows}
        if "read_source" not in tools or not tools & {"failure_groups", "correlate", "stream_inventory",
                "loader_follow", "loader_field_summary", "loader_query", "wait_capture", "capture_status"}:
            raise ValueError("source-only retry is prohibited; acquire real deterministic or authenticated research evidence")
        approved = set(self.intake["profile"]["modules"])
        source_rows = [row for row in rows if row["action"]["tool"] == "read_source"
                       and row["action"]["arguments"]["path"] in approved]
        if not source_rows or any(row["result"].get("sha256") != digest(
                self.sources.allowed(row["action"]["arguments"]["path"]).read_bytes()) for row in source_rows):
            raise ValueError("retry requires a current approved module source receipt")
        group = read(Path(entry["group"]))
        semantic_key = read(Path(entry["request"]))["rule"]
        gap_ids = [key for key, value in self.evidence.groups.items() if value[0] == semantic_key]
        if not gap_ids:
            raise ValueError("replay the pending feature failure_groups before retrying its repair")
        originals = {}
        for path in self.intake["profile"]["modules"]:
            raw = self.sources.allowed(path, write=True).read_bytes()
            text = raw.decode("utf-8")
            if len(raw) > 128 * 1024 or public_source(text)[1]:
                raise ValueError("repair source is oversized or contains local-only lines")
            originals[path] = text
        if sum(len(text.encode()) for text in originals.values()) > 240 * 1024:
            raise ValueError("repair source context is oversized")
        seal = digest([entry["request_sha256"], originals,
                       [{key: value for key, value in row.items() if key != "controller_revision"} for row in rows]])
        folder = Path(self.spec["shared_ledger"]) / "EvidenceRetries" / seal
        response = folder / "Proposal.json"
        if response.exists():
            if not (folder / "Request.json").is_file() or not (folder / "Evidence.json").is_file():
                raise ValueError("saved retry has no reservation or evidence binding")
            saved = read(response)
            status = ("interrupted_candidate_staging" if saved["status"] == "candidate"
                      and not (folder / "Staged.json").exists() else saved["status"])
            return {"status": status, "retry_id": seal, "reused": True,
                    "gap_ids": gap_ids, "native_acceptance": "not_established"}
        if (folder / "Request.json").exists():
            return {"status": "interrupted_provider_request", "retry_id": seal}
        if self.stop():
            raise InterruptedError("repair paused")
        reserve(Path(self.spec["shared_ledger"]), folder, self.spec["authorization"], self.stop)
        finding = {**public_finding(group["rule"], group["cases"]), "acquired_evidence": rows}
        check_public(finding)
        record(folder / "Evidence.json", {"repair_id": repair_id, "evidence_sha256": digest(rows),
            "source_sha256": digest(originals), "controller_revision": self.spec["controller_revision"],
            "original_request_sha256": entry["request_sha256"]})
        try:
            proposal = candidate(originals, finding, self.intake["profile"], folder, self.spec["model"], self.spec["effort"])
        except BaseException as error:
            record(folder / "Failure.json", {"error_class": type(error).__name__})
            raise
        record(response, proposal)
        if proposal["status"] == "candidate":
            for path, text in proposal["sources"].items():
                public_text(text)
                if digest(self.sources.allowed(path, write=True).read_bytes()) != digest(originals[path].encode()):
                    raise ValueError("source changed while the provider was running")
            for path, text in proposal["sources"].items():
                if text == originals[path]:
                    continue
                self.sources.edit(path, digest(originals[path].encode()),
                    [{"start": 1, "end": len(originals[path].splitlines()) + 1, "text": text}])
            record(folder / "Staged.json", {"source_edits": self.sources.edits})
        return {"status": proposal["status"], "retry_id": seal, "gap_ids": gap_ids,
                "acquired_receipts": len(rows), "staged": proposal["status"] == "candidate",
                "next": "verify every affected gap before publication" if proposal["status"] == "candidate" else
                        "acquire an independently different scoped fact; do not retry unchanged evidence",
                "native_acceptance": "not_established"}
