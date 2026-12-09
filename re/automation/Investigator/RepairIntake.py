from pathlib import Path

from GapRepair.Run import validate_profile
from CatalogueReplay import pinned_file
from Investigator.Privacy import check_public
from Investigator.Storage import digest, read, record


def load_requests(binding):
    if binding is None:
        return None
    if set(binding) != {"manifest", "sha256"}:
        raise ValueError("repair intake requires an exact manifest pin")
    path = Path(binding["manifest"])
    if digest(path.read_bytes()) != binding["sha256"]:
        raise ValueError("repair intake manifest changed")
    value = read(path)
    if set(value) != {"schema", "profile", "pending", "catalogue"} or value["schema"] != 1:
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
    if not isinstance(value["pending"], list) or not 1 <= len(value["pending"]) <= 100:
        raise ValueError("repair intake requires one to one hundred pending requests")
    seen = set()
    for entry in value["pending"]:
        for name in ("request", "proposal", "group"):
            if digest(Path(entry[name]).read_bytes()) != entry[name + "_sha256"]:
                raise ValueError("repair request evidence changed")
        request, proposal, group = (read(Path(entry[name])) for name in ("request", "proposal", "group"))
        if (proposal.get("status") != "needs_evidence" or request["rule"] != digest(group["rule"])
                or request["catalogue_sha256"] != value["catalogue"]["sha256"]
                or entry["request_sha256"] in seen):
            raise ValueError("repair request is duplicate or has no bound evidence need")
        check_public(request["finding"])
        seen.add(entry["request_sha256"])
    return value


def import_charges(shared, intake):
    if intake is None:
        return
    for entry in intake["pending"]:
        request = Path(entry["request"])
        if request.resolve().is_relative_to(shared.resolve()):
            continue
        target = shared / "ImportedGapRequests" / entry["request_sha256"] / "Request.json"
        if target.exists():
            if digest(target.read_bytes()) != entry["request_sha256"]:
                raise ValueError("imported prior charge changed")
        else:
            target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            with target.open("xb") as output:
                output.write(request.read_bytes())
        record(target.parent / "Origin.json", {"request": str(request), "sha256": entry["request_sha256"],
                                              "meaning": "prior reservation only; no new model call"})
