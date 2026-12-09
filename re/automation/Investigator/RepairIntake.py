from pathlib import Path
import os
import secrets
from time import sleep

from GapRepair.Run import validate_profile
from CatalogueReplay import pinned_file
from Investigator.Privacy import check_public
from Investigator.Storage import authorize, digest, read, record
from Supervisor import Busy, lock


def load_requests(binding):
    if binding is None:
        return None
    if set(binding) != {"manifest", "sha256"}:
        raise ValueError("repair intake requires an exact manifest pin")
    path = Path(binding["manifest"])
    if digest(path.read_bytes()) != binding["sha256"]:
        raise ValueError("repair intake manifest changed")
    value = read(path)
    if set(value) != {"schema", "profile", "pending", "catalogue", "reservations"} or value["schema"] != 1:
        raise ValueError("invalid repair intake manifest")
    validate_profile(value["profile"])
    check_public(value["profile"])
    catalogue = value["catalogue"]
    report_path = Path(catalogue["report"])
    report = read(report_path)
    pinned_file(report_path, catalogue["sha256"])
    plan_path = report_path.parent / "AuthoringPlan.json"
    pinned_file(plan_path, catalogue["plan_sha256"])
    if report["plan_sha256"] != read(plan_path)["inputs_sha256"]:
        raise ValueError("repair catalogue plan binding changed")
    if not isinstance(value["pending"], list) or not 0 <= len(value["pending"]) <= 100:
        raise ValueError("repair intake exceeds one hundred pending requests")
    if not isinstance(value["reservations"], list) or len(value["reservations"]) > 10000:
        raise ValueError("repair reservation intake exceeds its limit")
    reservations = set()
    for entry in value["reservations"]:
        if digest(Path(entry["request"]).read_bytes()) != entry["request_sha256"] or entry["request_sha256"] in reservations:
            raise ValueError("prior repair reservation changed or was duplicated")
        reservations.add(entry["request_sha256"])
    seen = set()
    for entry in value["pending"]:
        for name in ("request", "proposal", "group"):
            if digest(Path(entry[name]).read_bytes()) != entry[name + "_sha256"]:
                raise ValueError("repair request evidence changed")
        request, proposal, group = (read(Path(entry[name])) for name in ("request", "proposal", "group"))
        if "outcome" in entry:
            outcome_path = Path(entry["outcome"])
            if digest(outcome_path.read_bytes()) != entry["outcome_sha256"]:
                raise ValueError("repair outcome changed")
            outcome = read(outcome_path)
            if (outcome["status"] != "needs_evidence" or outcome["proposal_sha256"] != entry["proposal_sha256"]
                    or digest(Path(outcome["offline"]).read_bytes()) != outcome["offline_sha256"]
                    or read(Path(outcome["offline"]))["status"] != "needs_evidence"):
                raise ValueError("offline evidence need is not bound to the active candidate")
        if ((proposal.get("status") != "needs_evidence" and not (proposal.get("status") == "candidate" and "outcome" in entry)) or request["rule"] != digest(group["rule"])
                or request["catalogue_sha256"] != value["catalogue"]["sha256"]
                or entry["request_sha256"] in seen or entry["request_sha256"] not in reservations):
            raise ValueError("repair request is duplicate or has no bound evidence need")
        check_public(request["finding"])
        seen.add(entry["request_sha256"])
    return value


def import_charges(shared, intake, authorization, stop):
    shared.mkdir(parents=True, mode=0o700, exist_ok=True)
    while True:
        try:
            descriptor = lock(shared / "Repair.lock")
            break
        except Busy:
            if stop():
                raise InterruptedError("paused while waiting to admit prior charges")
            sleep(0.25)
    try:
        import_locked(shared, intake)
        authorize(shared, authorization)
    finally:
        os.close(descriptor)


def import_locked(shared, intake):
    if intake is None:
        return
    for entry in intake["reservations"]:
        request = Path(entry["request"])
        if request.resolve().is_relative_to(shared.resolve()):
            continue
        target = shared / "ImportedGapRequests" / entry["request_sha256"] / "Request.json"
        if target.exists():
            if digest(target.read_bytes()) != entry["request_sha256"]:
                raise ValueError("imported prior charge changed")
        else:
            raw = request.read_bytes()
            if digest(raw) != entry["request_sha256"]:
                raise ValueError("prior charge changed during admission")
            target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            staged = target.with_name(".Import-" + secrets.token_hex(16))
            with staged.open("xb") as output:
                output.write(raw)
                output.flush()
                os.fsync(output.fileno())
            os.replace(staged, target)
        record(target.parent / "Origin.json", {"request": str(request), "sha256": entry["request_sha256"],
                                              "meaning": "prior reservation only; no new model call"})
