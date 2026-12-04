import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from ApplicationWorkers.ApplicationProtocol import write_new
from Sessions import write_private
from Supervisor import lock


PLAN = "ProgrammeCataloguePlan.json"
RESULT = "ProgrammeCatalogueResult.json"
REQUEST = "ProgrammeCatalogueControl.json"


def read(path):
    return json.loads(path.read_bytes())


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def revision(root):
    return subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True, timeout=15
    ).strip()


def request(directory, action):
    write_private(directory / REQUEST, {"action": action})


def run_chunk(root, directory, seconds, arguments, chunk, invocation_directory):
    catalogue = directory / "Catalogue"
    pause_file = catalogue / "CataloguePause.json"
    command = [
        sys.executable, "-B", str(root / "re/automation/InferenceGrid/RunFeatureCatalogue.py"),
        "--directory", str(catalogue), "--batch-format", "solidworks",
        "--max-seconds", str(seconds), *arguments,
    ]
    log_path = directory / f"CatalogueChunk{chunk:06}.log"
    started = time.monotonic()
    with log_path.open("xb") as log:
        with subprocess.Popen(
            command, cwd=invocation_directory, stdin=subprocess.DEVNULL, stdout=log,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0,
            start_new_session=sys.platform != "win32",
        ) as child:
            while True:
                try:
                    if (directory / REQUEST).exists() and catalogue.is_dir() and not pause_file.exists():
                        write_private(pause_file, {"paused": True})
                    exit_code = child.wait(timeout=1)
                    break
                except subprocess.TimeoutExpired:
                    continue
                except KeyboardInterrupt:
                    if not (directory / REQUEST).exists():
                        request(directory, "pause")
    return exit_code, round(time.monotonic() - started, 3)


def progress_signature(report):
    return {
        key: report.get(key)
        for key in ("plan_sha256", "features", "counts")
    } | {"native_verified_samples": report.get("native_verified_samples"), "scopes": {
        scope: (value.get("status"), [(job.get("id"), job.get("state")) for job in value.get("jobs", [])])
        for scope, value in (report.get("scopes") or report.get("samples") or {}).items()
    }}


def chunk_report(directory, plan_hash, chunk, exit_code, elapsed):
    source = directory / "Catalogue" / "CatalogueResult.json"
    data = source.read_bytes() if source.is_file() else None
    published_digest = sha256(data) if data is not None else None
    report = json.loads(data) if data is not None else {}
    if exit_code not in (0, 2) or report.get("status") not in {"paused", "coverage_incomplete", "completed"}:
        status = "failed"
    elif report["status"] == "completed":
        status = "completed"
    elif (directory / REQUEST).exists():
        status = {"pause": "paused", "stop": "stopped"}[read(directory / REQUEST)["action"]]
    else:
        status = report["status"]
    snapshot = None
    if data is not None:
        snapshot = f"CatalogueChunk{chunk:06}.json"
        write_new(directory / snapshot, data)
    record = {
        "schema": 1, "plan_sha256": plan_hash, "chunk": chunk, "status": status,
        "catalogue_status": report.get("status"), "catalogue_exit_code": exit_code,
        "elapsed_seconds": elapsed, "catalogue_result": snapshot,
        "catalogue_result_sha256": published_digest,
        "progress_sha256": sha256(json.dumps(progress_signature(report), sort_keys=True).encode()),
    }
    return record


def main(root, directory, seconds, arguments, resume, pause, stop):
    root = Path(root).resolve(strict=True)
    directory = Path(directory).resolve()
    plan_path = directory / PLAN
    result_path = directory / RESULT
    request_path = directory / REQUEST
    if directory.is_relative_to(root):
        raise ValueError("use a new catalogue programme directory outside the source checkout")
    if not (resume or pause or stop):
        names = {value.partition("=")[0] for value in arguments}
        if not names & {"--catalogue", "--solidworks-catalogue"}:
            raise ValueError("catalogue programme requires a SOLIDWORKS catalogue")
        if names & {"--directory", "--max-seconds", "--batch-format", "--pause", "--resume", "--prepare-only"}:
            raise ValueError("catalogue run controls belong to the programme")
        directory.mkdir(mode=0o700)
    if not (pause or stop):
        descriptor = lock(directory / "ProgrammeCatalogue.lock")
    try:
        if not (resume or pause or stop):
            plan = {
                "schema": 1, "source_revision": revision(root), "source_root": str(root),
                "work_kind": "catalogue", "chunk_seconds": seconds, "arguments": arguments,
                "invocation_directory": str(Path.cwd()),
            }
            write_private(plan_path, plan)
        plan_bytes = plan_path.read_bytes()
        plan = json.loads(plan_bytes)
        plan_hash = sha256(plan_bytes)
        if plan.get("schema") != 1 or plan.get("source_root") != str(root) or plan.get("source_revision") != revision(root):
            raise ValueError("catalogue programme requires its original pinned checkout")
        if pause or stop:
            action = "stop" if stop else "pause"
            request(directory, action)
            catalogue = directory / "Catalogue"
            if catalogue.is_dir():
                write_private(catalogue / "CataloguePause.json", {"paused": True})
            return {"status": "stopping" if stop else "pausing", "directory": str(directory)}
        previous = read(result_path) if result_path.exists() else None
        if previous is not None and previous.get("plan_sha256") != plan_hash:
            raise ValueError("catalogue programme result does not match its saved plan")
        if previous is not None and previous.get("status") in {"completed", "stopped"}:
            return previous
        if request_path.exists() and read(request_path)["action"] == "stop":
            result = {**(previous or {}), "plan_sha256": plan_hash, "status": "stopped", "directory": str(directory)}
            write_private(result_path, result)
            return result
        request_path.unlink(missing_ok=True)
        catalogue = directory / "Catalogue"
        saved = any((catalogue / name).is_file() for name in ("CatalogueRun.json", "AuthoringRun.json"))
        if catalogue.exists() and not saved:
            raise ValueError("catalogue preparation was interrupted before its ledger was saved")
        cmd_args = ["--resume"] if saved else plan["arguments"]
        chunk = 1 + max(
            (int(path.stem.removeprefix("CatalogueChunk")) for path in directory.glob("CatalogueChunk*.log")),
            default=0,
        )
        while not request_path.exists():
            if revision(root) != plan["source_revision"]:
                raise ValueError("catalogue programme checkout changed during execution")
            print(f"solidworks catalogue chunk {chunk} started", file=sys.stderr, flush=True)
            exit_code, elapsed = run_chunk(
                root, directory, plan["chunk_seconds"], cmd_args, chunk,
                plan["invocation_directory"],
            )
            record = chunk_report(directory, plan_hash, chunk, exit_code, elapsed)
            if (
                record["status"] == "coverage_incomplete" and previous
                and elapsed < plan["chunk_seconds"]
                and record["progress_sha256"] == previous["progress_sha256"]
            ):
                record["status"] = "blocked"
            record["directory"] = str(directory)
            write_new(directory / f"CatalogueChunk{chunk:06}Receipt.json", (json.dumps(record, sort_keys=True) + "\n").encode())
            write_private(result_path, record)
            print(f"solidworks catalogue chunk {chunk} {record['status']}", file=sys.stderr, flush=True)
            if record["status"] != "coverage_incomplete":
                return record
            previous = record
            cmd_args = ["--resume"]
            chunk += 1
        action = read(request_path)["action"]
        result = {**(previous or {}), "plan_sha256": plan_hash, "status": "stopped" if action == "stop" else "paused", "directory": str(directory)}
        write_private(result_path, result)
        return result
    finally:
        if not (pause or stop):
            os.close(descriptor)
