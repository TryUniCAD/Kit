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
    reservations = []
    for request in sorted([*scope.glob("*/Request.json"), *scope.glob("*/Retry-*/Request.json")]):
        reservations.append({"request": str(request.resolve()), "request_sha256": digest(request.read_bytes())})
    for group in sorted(scope.glob("*/Group.json")):
        folder = group.parent
        attempts = [folder / "Request.json", *sorted(folder.glob("Retry-*/Request.json"))]
        attempts = [request for request in attempts if request.is_file()]
        if not attempts:
            continue
        request = attempts[-1]
        proposal = request.parent / "Proposal.json"
        if not proposal.is_file():
            continue
        outcome = None
        status = read(proposal).get("status")
        if status == "candidate":
            outcome_path = folder / "Outcome.json"
            if outcome_path.is_file():
                outcome_value = read(outcome_path)
                if outcome_value.get("proposal_sha256") != digest(proposal.read_bytes()):
                    raise ValueError("active repair outcome differs from its proposal")
                if outcome_value.get("status") == "needs_evidence":
                    outcome = {"outcome": str(outcome_path.resolve()), "outcome_sha256": digest(outcome_path.read_bytes())}
            else:
                matched = []
                for offline_path in folder.glob("Offline-*.json"):
                    offline = read(offline_path)
                    for reader in (scope.parent / "Baseline").glob("*"):
                        expected = digest([reader.name, read(group), read(proposal),
                                           read(request)["catalogue_sha256"], offline.get("image")])
                        if offline_path.name == "Offline-" + expected + ".json":
                            matched.append((offline_path, offline))
                if len(matched) > 1:
                    raise ValueError("legacy active candidate has ambiguous offline outcome bindings")
                if matched and matched[0][1].get("status") == "needs_evidence":
                    offline_path = matched[0][0]
                    outcome_path = output.parent / "OutcomeSnapshots" / (digest([str(proposal), digest(proposal.read_bytes())]) + ".json")
                    record(outcome_path, {"status": "needs_evidence", "proposal_sha256": digest(proposal.read_bytes()),
                        "offline": str(offline_path.resolve()), "offline_sha256": digest(offline_path.read_bytes())})
                    outcome = {"outcome": str(outcome_path.resolve()), "outcome_sha256": digest(outcome_path.read_bytes())}
                elif not matched and any(read(path).get("status") == "needs_evidence" for path in folder.glob("Offline-*.json")):
                    raise ValueError("legacy candidate needs an exact active offline outcome binding before export")
        if status != "needs_evidence" and outcome is None:
            continue
        original = read(request)
        if original["catalogue_sha256"] != digest(catalogue.read_bytes()):
            raise ValueError("request catalogue binding changed")
        pending.append({"request": str(request.resolve()), "request_sha256": digest(request.read_bytes()),
                        "proposal": str(proposal.resolve()), "proposal_sha256": digest(proposal.read_bytes()),
                        "group": str(group.resolve()), "group_sha256": digest(group.read_bytes()),
                        **(outcome or {})})
    value = {"schema": 1, "profile": settings, "pending": pending, "reservations": reservations,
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
