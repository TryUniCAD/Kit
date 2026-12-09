import argparse
from pathlib import Path

from Investigator.Storage import digest, read, record
from GapRepair.Run import validate_profile


def export_requests(scope, profile, catalogue, store, output):
    settings = validate_profile(read(profile))
    report = read(catalogue)
    plan = catalogue.parent / "AuthoringPlan.json"
    if report["plan_sha256"] != read(plan)["inputs_sha256"]:
        raise ValueError("evidence request catalogue and plan disagree")
    pending = []
    for request in sorted(scope.glob("*/Request.json")):
        folder = request.parent
        proposal, group = folder / "Proposal.json", folder / "Group.json"
        if not proposal.is_file() or read(proposal).get("status") != "needs_evidence":
            continue
        original = read(request)
        if original["catalogue_sha256"] != digest(catalogue.read_bytes()):
            raise ValueError("request catalogue binding changed")
        pending.append({"request": str(request.resolve()), "request_sha256": digest(request.read_bytes()),
                        "proposal": str(proposal.resolve()), "proposal_sha256": digest(proposal.read_bytes()),
                        "group": str(group.resolve()), "group_sha256": digest(group.read_bytes())})
    value = {"schema": 1, "profile": settings, "pending": pending,
             "catalogue": {"report": str(catalogue.resolve()), "sha256": digest(catalogue.read_bytes()),
                           "plan_sha256": digest(plan.read_bytes()), "store": str(store.resolve())}}
    record(output, value)
    return {"manifest": str(output.resolve()), "sha256": digest(output.read_bytes()), "requests": len(pending)}


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("scope", "profile", "catalogue", "store", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(export_requests(args.scope, args.profile, args.catalogue, args.store, args.output)))
