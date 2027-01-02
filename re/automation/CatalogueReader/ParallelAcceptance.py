import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("root", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("launcher", type=Path)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    directory = args.directory.resolve(strict=True)
    catalogue = json.loads((root / "re/solidworks/PlannerCatalog/Sources/FeaturePlan.json").read_bytes())
    for family in catalogue["families"]:
        family["subfeatures"] = [feature for feature in family["subfeatures"] if feature["id"] == "family:extrude:boss-base-extrude"]
    selected = directory / "Catalogue.json"
    selected.write_text(json.dumps(catalogue), encoding="utf-8")
    run = directory / "Run"
    reply = subprocess.run(
        [str(args.launcher), "run", "--root", str(root), "solidworks", "--offline", "--catalogue", str(selected), "--directory", str(run), "--max-seconds", "180", "--reserved-memory-mib", "0"],
        cwd=directory, capture_output=True, text=True, timeout=600, check=False,
        env={**os.environ, "KIT_NATIVE_API_DIRECTORY": str(directory / "NativeApi")},
    )
    (directory / "Stdout.log").write_text(reply.stdout, encoding="utf-8")
    (directory / "Stderr.log").write_text(reply.stderr, encoding="utf-8")
    if reply.returncode not in (0, 2):
        raise ValueError(f"catalogue command failed: {reply.returncode}: {reply.stderr[-4096:]}")
    programme = json.loads(reply.stdout)
    if programme != json.loads((run / "ProgrammeCatalogueResult.json").read_bytes()):
        raise ValueError("programme output differs from its saved result")
    snapshot = run / programme["catalogue_result"]
    if hashlib.sha256(snapshot.read_bytes()).hexdigest() != programme["catalogue_result_sha256"]:
        raise ValueError("catalogue snapshot differs from its sealed receipt")
    scope = run / "Catalogue"
    if snapshot.read_bytes() != (scope / "CatalogueResult.json").read_bytes():
        raise ValueError("catalogue snapshot differs from the child report")
    report = json.loads(snapshot.read_bytes())
    if report["supervisor_failures"] or report["scopes"]["p03-blind-boss.solidworks"]["status"] != "completed":
        raise ValueError("parallel catalogue did not complete its registered scope")
    pool = json.loads((scope / "SolidworksReaderPool.json").read_bytes())
    if pool["mode"] != "worker_processes" or pool["shared_reader"] or not 2 <= pool["worker_ceiling"] <= 64 or pool["memory_accounting"] != "supervisor_session_process_group":
        raise ValueError("default catalogue did not select independent decoder workers")
    effective = json.loads(Path(pool["configuration"]).read_bytes())
    effective_registry = json.loads(Path(effective["registry"]).read_bytes())
    decoder = effective_registry["runners"]["inference.rescan"]
    if decoder["initial_peak_memory_mib"] < decoder["max_memory_mib"]:
        raise ValueError("parallel admission omitted an independent SDK memory reservation")
    config = json.loads((scope / "Supervisor.json").read_bytes())
    registry = json.loads((scope / "Registry.json").read_bytes())
    runner = registry["runners"]["inference.rescan"]
    width = 1
    if runner.get("group_protocol") == 1:
        width = int(runner["argv"][runner["argv"].index("--parallel-members") + 1])
        if width != runner["threads"] or width != runner["group_max_members"] or runner["max_memory_mib"] != width * 768:
            raise ValueError("parallel member CPU and memory reservations differ from decoder width")
    if config["pools"][runner["pool"]]["max_sessions"] * width != pool["worker_ceiling"]:
        raise ValueError("parallel decoder ceiling differs from its owned process capacity")
    if (scope / "ReaderSessions").exists():
        raise ValueError("parallel catalogue unexpectedly started a shared SDK reader")
    sys.path[:0] = [str(root / "re/automation"), str(root / "src")]
    from Ledger import Ledger
    from convert import open_document

    completed = []
    with Ledger(scope / "Store") as state:
        for row in state.db.execute("SELECT id,definition,snapshot,result,state FROM jobs ORDER BY id"):
            definition = json.loads(row["definition"])
            if definition["kind"] != "inference.rescan":
                continue
            if row["state"] != "completed":
                raise ValueError("parallel rescan did not settle through the controller")
            records = json.loads(state.objects.path(row["result"]).read_bytes())["result"]["records"]
            execution = records["decoder_execution"]
            if execution["pid"] <= 0 or execution["finished_monotonic_ns"] <= execution["started_monotonic_ns"]:
                raise ValueError("rescan has no actual SDK execution interval")
            source = json.loads(row["snapshot"])["inputs"]["source"]["sha256"]
            document = open_document(state.objects.path(source).read_bytes(), source_format="solidworks.sldprt", strict=True, include_brep=False, include_tessellation=False)
            expected = hashlib.sha256(document.to_json(indent=None).encode("utf-8")).hexdigest()
            if records["neutral_sha256"] != expected:
                raise ValueError("parallel decode differs from an independent serial SDK read")
            if records["portable_complete"] or records["native_acceptance"] != "not_established":
                raise ValueError("parallel execution changed research qualification")
            completed.append({"job": row["id"], "source_sha256": source, "neutral_sha256": expected, **execution})
    overlaps = [
        min(left["finished_monotonic_ns"], right["finished_monotonic_ns"]) - max(left["started_monotonic_ns"], right["started_monotonic_ns"])
        for index, left in enumerate(completed) for right in completed[index + 1:]
        if left["pid"] != right["pid"]
    ]
    peak_overlap = max(overlaps, default=0)
    evidence = {"mode": pool["mode"], "completed": len(completed), "reader_pids": sorted({item["pid"] for item in completed}), "maximum_pair_overlap_ns": peak_overlap, "decodes": completed}
    (directory / "ParallelAcceptance.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    if len(completed) < 2 or peak_overlap <= 0:
        raise ValueError("actual SDK decode intervals did not overlap across independent processes")
    events = [json.loads(line) for line in (scope / "OfflineSupervisor.log").read_text(encoding="utf-8").splitlines()]
    finishes = [event for event in events if event.get("event") == "finished" and event["job"] in {item["job"] for item in completed}]
    if len(finishes) != len(completed) or any(event["stale"] or event["receipt"]["orphan"] or event["receipt"]["exit_status"] != 0 for event in finishes):
        raise ValueError("parallel workers did not retain clean current-claim exit receipts")
    print(json.dumps({key: value for key, value in evidence.items() if key != "decodes"}))


if __name__ == "__main__":
    main()
