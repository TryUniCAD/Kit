from pathlib import Path
import re

from Investigator.Storage import digest, read
from Records import digest as record_digest


def bind_catalogue(catalogue, store):
    catalogue, store = catalogue.resolve(strict=True), store.resolve(strict=True)
    plan = catalogue.parent / "AuthoringPlan.json"
    binding = {"report": str(catalogue), "sha256": digest(catalogue.read_bytes()), "store": str(store)}
    if not plan.is_file():
        if not re.fullmatch(r"CatalogueChunk[0-9]{6}\.json", catalogue.name) or store != catalogue.parent / "Catalogue/Store":
            raise ValueError("catalogue has no adjacent plan or authenticated programme layout")
        plan = store.parent / "AuthoringPlan.json"
        paths = programme_paths(catalogue)
        binding["run_binding"] = {key: {"path": str(path), "sha256": digest(path.read_bytes())} for key, path in paths.items()}
    binding.update(plan=str(plan), plan_sha256=digest(plan.read_bytes()))
    validate_catalogue(binding)
    return binding


def validate_catalogue(binding):
    catalogue = Path(binding["report"])
    plan_path = Path(binding.get("plan", catalogue.parent / "AuthoringPlan.json"))
    if digest(catalogue.read_bytes()) != binding["sha256"] or digest(plan_path.read_bytes()) != binding["plan_sha256"]:
        raise ValueError("catalogue or authoring plan changed")
    report, plan = read(catalogue), read(plan_path)
    if report["plan_sha256"] != plan["inputs_sha256"]:
        raise ValueError("capture result and authoring plan disagree")
    if "run_binding" in binding:
        run = binding["run_binding"]
        expected = programme_paths(catalogue)
        if set(run) != set(expected) or plan_path != catalogue.parent / "Catalogue/AuthoringPlan.json" or Path(binding["store"]) != catalogue.parent / "Catalogue/Store":
            raise ValueError("programme evidence binding changed its canonical layout")
        for key, path in expected.items():
            if Path(run[key]["path"]) != path or digest(path.read_bytes()) != run[key]["sha256"]:
                raise ValueError("programme evidence custody changed")
        programme, author, receipt = (read(expected[key]) for key in ("programme_plan", "authoring_run", "chunk_receipt"))
        if "recovery" in expected:
            receipt = recovered_receipt(catalogue, receipt, run, report)
        if (receipt["plan_sha256"] != digest(expected["programme_plan"].read_bytes())
                or receipt["catalogue_result"] != catalogue.name or receipt["catalogue_result_sha256"] != binding["sha256"]
                or author["plan_sha256"] != record_digest(plan) or programme["source_revision"] != plan["source_revision"]):
            raise ValueError("sealed programme receipt does not authenticate its native plan")
    return report, plan


def programme_paths(catalogue):
    if not re.fullmatch(r"CatalogueChunk[0-9]{6}\.json", catalogue.name):
        raise ValueError("unexpected programme snapshot name")
    paths = {"programme_plan": catalogue.parent / "ProgrammeCataloguePlan.json",
             "authoring_run": catalogue.parent / "Catalogue/AuthoringRun.json",
             "chunk_receipt": catalogue.with_name(catalogue.stem + "Receipt.json")}
    if read(paths["chunk_receipt"]).get("catalogue_result") is None:
        suffix = catalogue.stem[-6:]
        paths.update(recovery=catalogue.with_name(f"RecoveredCaptureChunk{suffix}Receipt.json"),
                     child_exit=catalogue.with_name(catalogue.stem + "Exit.json"),
                     child_log=catalogue.with_suffix(".log"))
    return paths


def recovered_receipt(catalogue, original, run, report):
    chunk = int(catalogue.stem[-6:])
    exited = read(Path(run["child_exit"]["path"]))
    recovered = read(Path(run["recovery"]["path"]))
    published = read(Path(run["child_log"]["path"]))
    if (original["schema"] != 1 or original["chunk"] != chunk or original["status"] != "failed"
            or original["catalogue_exit_code"] != 1 or original["catalogue_result_sha256"] is not None
            or original["child_exit_sha256"] != run["child_exit"]["sha256"]
            or exited["chunk"] != chunk or exited["plan_sha256"] != original["plan_sha256"]
            or exited["exit_code"] != 1 or report["status"] != "failed"
            or published != {**report, "result": str(catalogue.parent / "Catalogue/CatalogueResult.json")}):
        raise ValueError("recovered snapshot differs from its failed child")
    expected = {**original, "catalogue_result": catalogue.name,
                "catalogue_result_sha256": digest(catalogue.read_bytes()),
                "catalogue_status": "failed", "native_capture_pending": True}
    if recovered != {"schema": 1, "original_receipt_sha256": run["chunk_receipt"]["sha256"], "recovered": expected}:
        raise ValueError("recovery receipt differs from its sealed chunk")
    return expected
