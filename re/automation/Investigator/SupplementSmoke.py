import subprocess
import sys
from shutil import copytree
from threading import Event
from time import monotonic, sleep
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
from GapRepair.CatalogueBinding import bind_catalogue
from Records import digest as record_digest
from EncoderRoundTrip.BackgroundRepairs import BackgroundRepairs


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
    record(work / "AuthoringPlan.json", {"inputs_sha256": report["plan_sha256"], "samples": samples,
                                         "source_revision": git(ROOT, "rev-parse", "HEAD")})
    return {"report": str(work / "CatalogueResult.json"), "store": str(work / "Store"),
            "sha256": digest((work / "CatalogueResult.json").read_bytes()), "plan_sha256": digest((work / "AuthoringPlan.json").read_bytes())}


def exercise(work):
    work.mkdir(parents=True)
    old, new = capture(work / "Old", False), capture(work / "New", True)
    programme = work / "Programme"
    copytree(work / "New", programme / "Catalogue")
    plan = read(programme / "Catalogue/AuthoringPlan.json")
    record(programme / "ProgrammeCataloguePlan.json", {"schema": 1, "source_revision": plan["source_revision"], "source_root": str(ROOT)})
    record(programme / "Catalogue/AuthoringRun.json", {"plan_sha256": record_digest(plan)})
    chunk = programme / "CatalogueChunk000001.json"
    chunk.write_bytes(Path(new["report"]).read_bytes())
    record(programme / "CatalogueChunk000001Receipt.json", {"plan_sha256": digest((programme / "ProgrammeCataloguePlan.json").read_bytes()),
        "catalogue_result": chunk.name, "catalogue_result_sha256": digest(chunk.read_bytes())})
    new = bind_catalogue(chunk, programme / "Catalogue/Store")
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
    late_publication(work, old, new, profile, base, key, groups[0][key], folder)
    record(work / "Proof.json", {"status": "passed", "real_corpus_comparison": True,
        "new_native_case_in_same_rule": True, "supplemental_intake_validated": True,
        "authenticated_sealed_programme_chunk": True,
        "late_intake_publication_unblocks_supplement": True,
        "unchanged_replay_reuses_intake": True, "prior_charge_and_proposal_preserved": True,
        "new_provider_calls": 0, "native_acceptance": "not_established"})


def late_publication(work, old, new, profile, base, key, old_group, original_folder):
    directory = work / "LateProgramme"
    copytree(work / "Programme/Catalogue", directory / "Catalogue")
    chunk = directory / "CatalogueChunk000001.json"
    chunk.write_bytes(Path(new["report"]).read_bytes())
    plan = {"schema": 1, "source_revision": base, "source_root": str(ROOT), "codex_repair": profile}
    record(directory / "ProgrammeCataloguePlan.json", plan)
    plan_hash = digest((directory / "ProgrammeCataloguePlan.json").read_bytes())
    chunk_receipt = {"plan_sha256": plan_hash, "catalogue_result": chunk.name,
                     "catalogue_result_sha256": digest(chunk.read_bytes()), "chunk": 1}
    record(directory / "CatalogueChunk000001Receipt.json", chunk_receipt)
    shared = work / "LateShared"
    scope = shared / sha256(json_bytes([base, {name: value for name, value in profile.items() if name != "max_calls"}]))
    for name in ("Request.json", "Proposal.json", "Group.json"):
        target = scope / key / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((original_folder / name).read_bytes())
    context = {"source": {"path": old["report"], "sha256": old["sha256"]}, "state": str(shared)}
    repairs = BackgroundRepairs(ROOT, directory, plan, plan_hash, context)
    original_run = repairs.run_entry
    gate = Event()
    def delayed(entry):
        if entry["seed"] and not gate.wait(60):
            raise RuntimeError("late publication fixture did not release its first snapshot")
        return original_run(entry)
    repairs.run_entry = delayed
    try:
        repairs.submit({"catalogue_result_sha256": old["sha256"]}, seed=True)
        repairs.submit(chunk_receipt)
        deadline = monotonic() + 45
        while not any(read(path).get("supplemental_blocker") for path in repairs.queue.glob("*.Result.json")):
            if monotonic() >= deadline:
                raise RuntimeError("later snapshot did not reach its real missing-intake dependency")
            sleep(0.05)
    finally:
        gate.set()
        repairs.close()
    supplemented = [read(path) for path in repairs.queue.glob("*.Result.json") if read(path).get("supplemental_evidence_requests")]
    if not supplemented or len(list(shared.rglob("Request.json"))) != 1:
        raise RuntimeError("published first intake did not automatically advance the waiting supplement without a model call")
    resumed = BackgroundRepairs(ROOT, directory, plan, plan_hash, context)
    resumed.submit(chunk_receipt)
    resumed.close()
    if len(list(shared.rglob("Request.json"))) != 1:
        raise RuntimeError("unchanged resumed supplement duplicated a provider reservation")


if __name__ == "__main__":
    exercise(Path(sys.argv[1]))
