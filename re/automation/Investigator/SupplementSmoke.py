import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src")]
from Investigator.Storage import read, record, digest, git
from Investigator.Evidence import Evidence
from Investigator.RepairIntake import load_requests
from GapRepair.EvidenceRequests import export_requests
from GapRepair.Groups import public_finding
from GapRepair.Run import process
from CatalogueReplay import completed_result, json_bytes, sha256
from Artifacts import Artifacts


def capture(work, grouped):
    args = [sys.executable, str(ROOT / "re/solidworks/CatalogueEvidence/OfflineReplayFixture.py"), str(work), "fresh_process"]
    if grouped:
        args.append("--grouped")
    subprocess.run(args, capture_output=True, check=True, timeout=120)
    report = read(work / "CatalogueResult.json")
    store = Artifacts(work / "Store", create=False)
    samples = {}
    for identity, sample in report["samples"].items():
        job = next(row for row in sample["jobs"] if row["kind"].startswith("capture."))
        _, records = completed_result(store, job)
        samples[identity] = {"feature": "family:extrude:boss-base-extrude", "case": records["case"]}
    record(work / "AuthoringPlan.json", {"inputs_sha256": report["plan_sha256"], "samples": samples})
    return {"report": str(work / "CatalogueResult.json"), "store": str(work / "Store"),
            "sha256": digest((work / "CatalogueResult.json").read_bytes()), "plan_sha256": digest((work / "AuthoringPlan.json").read_bytes())}


def exercise(work):
    work.mkdir(parents=True)
    old, new = capture(work / "Old", False), capture(work / "New", True)
    feature = "family:extrude:boss-base-extrude"
    groups = []
    for index, descriptor in enumerate((old, new)):
        evidence = Evidence([descriptor], work / ("Replay" + str(index)))
        evidence.failures(feature)
        groups.append({value[0]: value[1] for value in evidence.groups.values()})
    key = next(key for key, group in groups[0].items() if group["rule"]["field"] and key in groups[1]
               and len(groups[1][key]["cases"]) > len(group["cases"]))
    profile = {"image": "sha256:" + "a" * 64, "modules": ["src/convert/adapters/solidworks/Core/Extrusion/ReadEndMode.py"],
               "guidance": "supplemental native corpus process fixture", "max_calls": 1}
    profile_path = work / "Profile.json"
    record(profile_path, profile)
    shared = work / "Shared"
    base = git(ROOT, "rev-parse", "HEAD")
    scope = shared / sha256(json_bytes([base, {key: value for key, value in profile.items() if key != "max_calls"}]))
    folder = scope / key
    record(folder / "Group.json", groups[0][key])
    record(folder / "Request.json", {"rule": key, "catalogue_sha256": old["sha256"],
                                    "finding": public_finding(groups[0][key]["rule"], groups[0][key]["cases"])})
    record(folder / "Proposal.json", {"status": "needs_evidence"})
    export_requests(scope, profile_path, Path(old["report"]), Path(old["store"]), scope / "EvidenceRequests.json")
    custody = {str(path): digest(path.read_bytes()) for path in folder.glob("*.json")}
    first = process(ROOT, Path(new["report"]), new["sha256"], profile, shared, base, lambda: False, store=Path(new["store"]))
    binding = first["supplemental_evidence_requests"][0]
    descriptor = {name: binding[name] for name in ("manifest", "sha256")}
    intake = load_requests(descriptor)
    if len(intake["pending"]) != 1 or intake["catalogue"]["sha256"] != new["sha256"]:
        raise RuntimeError("later same-rule corpus lost its distinct evidence intake")
    second = process(ROOT, Path(new["report"]), new["sha256"], profile, shared, base, lambda: False, store=Path(new["store"]))
    if first["supplemental_evidence_requests"] != second["supplemental_evidence_requests"]:
        raise RuntimeError("unchanged supplemental replay duplicated its intake")
    if len(list(shared.rglob("Request.json"))) != 1 or not all(digest(Path(path).read_bytes()) == pin for path, pin in custody.items()):
        raise RuntimeError("new evidence altered original proposal custody or charged a source-only call")
    record(work / "Proof.json", {"status": "passed", "real_corpus_comparison": True,
        "new_native_case_in_same_rule": True, "supplemental_intake_validated": True,
        "unchanged_replay_reuses_intake": True, "prior_charge_and_proposal_preserved": True,
        "new_provider_calls": 0, "native_acceptance": "not_established"})


if __name__ == "__main__":
    exercise(Path(sys.argv[1]))
