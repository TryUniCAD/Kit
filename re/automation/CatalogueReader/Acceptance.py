import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("launcher", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    directory = args.directory.resolve()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    catalogue = json.loads((root / "re/solidworks/PlannerCatalog/Sources/FeaturePlan.json").read_bytes())
    for family in catalogue["families"]:
        family["subfeatures"] = [feature for feature in family["subfeatures"] if feature["id"] == "family:extrude:boss-base-extrude"]
    selected = directory / "Catalogue.json"
    selected.write_text(json.dumps(catalogue), encoding="utf-8")
    run = directory / "Run"
    result = subprocess.run(
        [str(args.launcher), "run", "--root", str(root), "solidworks", "--offline", "--catalogue", str(selected), "--directory", str(run), "--max-seconds", "120", "--workers", "1", "--reserved-memory-mib", "0"],
        cwd=directory, capture_output=True, text=True, timeout=600, check=False,
        env={**os.environ, "KIT_NATIVE_API_DIRECTORY": str(directory / "NativeApi")},
    )
    (directory / "Stdout.log").write_text(result.stdout, encoding="utf-8")
    (directory / "Stderr.log").write_text(result.stderr, encoding="utf-8")
    if result.returncode not in (0, 2):
        raise ValueError(f"catalogue command failed: {result.returncode}: {result.stderr[-8192:]} {result.stdout[-2048:]}")
    programme = json.loads(result.stdout)
    if programme != json.loads((run / "ProgrammeCatalogueResult.json").read_bytes()):
        raise ValueError("catalogue programme output differs from its published result")
    snapshot_name = f"CatalogueChunk{programme['chunk']:06}.json"
    if programme["catalogue_result"] != snapshot_name:
        raise ValueError("catalogue programme did not publish its final chunk snapshot")
    snapshot = (run / snapshot_name).read_bytes()
    if hashlib.sha256(snapshot).hexdigest() != programme["catalogue_result_sha256"]:
        raise ValueError("catalogue programme snapshot differs from its receipt")
    catalogue_run = run / "Catalogue"
    if snapshot != (catalogue_run / "CatalogueResult.json").read_bytes():
        raise ValueError("catalogue programme snapshot differs from its final child report")
    report = json.loads(snapshot)
    if report["supervisor_failures"] or report["scopes"]["p03-blind-boss.solidworks"]["status"] != "completed":
        raise ValueError("real catalogue controller did not finish its P03 jobs")
    readers = []
    for endpoint in sorted((catalogue_run / "ReaderSessions").iterdir()):
        stopped = json.loads((endpoint / "Stopped.json").read_bytes())
        if stopped["directory"] != str(endpoint):
            raise ValueError("catalogue reader receipt differs from its owned endpoint")
        if stopped["reader_initializations"] != 1 or stopped["returncode"] != 0 or stopped["failures"] or stopped["cancelled"] is not None:
            raise ValueError("catalogue did not retain and close a healthy SDK reader")
        if stopped["reader_peak_memory_bytes"] <= 0 or stopped["memory_failure"] is not None:
            raise ValueError("resident process memory was not observed within its inherited runner budget")
        readers.append(stopped)
    latest = json.loads((catalogue_run / "SolidworksReaderSession.json").read_bytes())
    if len(readers) != programme["chunk"] or latest not in readers:
        raise ValueError("catalogue programme did not retain every chunk reader lifetime")
    active = [stopped for stopped in readers if stopped["requests"] > 0]
    if len(active) != 1:
        raise ValueError("catalogue rescans did not share exactly one active SDK reader")
    reader = active[0]
    sys.path[:0] = [str(root / "re/automation"), str(root / "src")]
    from Ledger import Ledger
    from convert import open_document

    completed = []
    with Ledger(catalogue_run / "Store") as state:
        for row in state.db.execute("SELECT definition,snapshot,result,state FROM jobs ORDER BY id"):
            definition = json.loads(row["definition"])
            if definition["kind"] != "inference.rescan":
                continue
            if row["state"] != "completed":
                raise ValueError("rescan did not settle through its ordinary controller receipt")
            records = json.loads(state.objects.path(row["result"]).read_bytes())["result"]["records"]
            identity = records["reader_session"]
            if identity["pid"] != reader["pid"] or identity["reader_initializations"] != 1 or identity["sdk_revision"] != reader["sdk_revision"]:
                raise ValueError("catalogue workers used different SDK readers")
            source = json.loads(row["snapshot"])["inputs"]["source"]["sha256"]
            content = state.objects.path(source).read_bytes()
            document = open_document(content, source_format="solidworks.sldprt", strict=True, include_brep=False, include_tessellation=False)
            expected = hashlib.sha256(document.to_json(indent=None).encode("utf-8")).hexdigest()
            if records["neutral_sha256"] != expected:
                raise ValueError("resident controller output differs from the independent ordinary SDK read")
            completed.append({"source_sha256": source, "neutral_sha256": expected, "reader": identity})
    if len(completed) < 2 or reader["requests"] != len(completed):
        raise ValueError("catalogue evidence does not establish reuse across distinct jobs")
    output = {"reader": reader, "reader_lifetimes": readers, "rescan_jobs": completed, "native_verification": {name: value["status"] for name, value in report.get("native_verification", {}).items()}, "exit_code": result.returncode}
    (directory / "Acceptance.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pid": reader["pid"], "reader_initializations": 1, "requests": reader["requests"], "completed": len(completed), "returncode": reader["returncode"]}))


if __name__ == "__main__":
    main()
