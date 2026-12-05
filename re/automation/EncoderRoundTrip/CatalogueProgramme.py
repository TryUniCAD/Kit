import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from ApplicationWorkers.ApplicationProtocol import write_new
from Sessions import write_private
from SolidworksCatalogueChunk import ENVIRONMENT as CHUNK_ENVIRONMENT
from SolidworksCatalogueChunk import TERMINAL as TERMINAL_CASE_JOBS
from Supervisor import lock


PLAN = "ProgrammeCataloguePlan.json"
RESULT = "ProgrammeCatalogueResult.json"
REQUEST = "ProgrammeCatalogueControl.json"
STOP = "ProgrammeCatalogueStop.json"


def read(path):
    return json.loads(path.read_bytes())


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def revision(root):
    return subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True, timeout=15
    ).strip()


def request(directory, action):
    write_private(directory / (STOP if action == "stop" else REQUEST), {"action": action})


def requested_action(directory):
    if (directory / STOP).exists():
        return "stop"
    control = directory / REQUEST
    return read(control)["action"] if control.exists() else None


def run_chunk(root, directory, seconds, arguments, chunk, invocation_directory, case_limit):
    catalogue = directory / "Catalogue"
    pause_file = catalogue / "CataloguePause.json"
    command = [
        sys.executable, "-B", str(root / "re/automation/InferenceGrid/RunFeatureCatalogue.py"),
        "--directory", str(catalogue), "--batch-format", "solidworks",
        "--max-seconds", "86400", *arguments,
    ]
    log_path = directory / f"CatalogueChunk{chunk:06}.log"
    environment = {**os.environ}
    environment.pop(CHUNK_ENVIRONMENT, None)
    if case_limit is not None:
        gate = directory / f"CatalogueChunk{chunk:06}Cases.json"
        write_new(gate, json.dumps({"store": str(catalogue / "Store"), "case_limit": case_limit}).encode())
        environment[CHUNK_ENVIRONMENT] = str(gate)
    started = time.monotonic()
    budget_reached = False
    with log_path.open("xb") as log:
        with subprocess.Popen(
            command, cwd=invocation_directory, stdin=subprocess.DEVNULL, stdout=log, env=environment,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0,
            start_new_session=sys.platform != "win32",
        ) as child:
            while True:
                try:
                    budget_reached = budget_reached or time.monotonic() - started >= seconds
                    if (budget_reached or requested_action(directory)) and catalogue.is_dir() and not pause_file.exists():
                        write_private(pause_file, {"paused": True})
                    exit_code = child.wait(timeout=1)
                    break
                except subprocess.TimeoutExpired:
                    continue
                except KeyboardInterrupt:
                    if not requested_action(directory):
                        request(directory, "pause")
    return exit_code, round(time.monotonic() - started, 3), budget_reached


def progress_signature(report):
    return {
        key: report.get(key)
        for key in ("plan_sha256", "features", "counts")
    } | {"native_verified_samples": report.get("native_verified_samples"), "scopes": {
        scope: (value.get("status"), [(job.get("id"), job.get("state")) for job in value.get("jobs", [])])
        for scope, value in (report.get("scopes") or report.get("samples") or {}).items()
    }}


def child_report(directory, chunk, exit_code):
    source = directory / "Catalogue" / "CatalogueResult.json"
    log_path = directory / f"CatalogueChunk{chunk:06}.log"
    if exit_code not in (0, 2) or not source.is_file():
        return None, {}
    data = source.read_bytes()
    report = json.loads(data)
    with log_path.open(encoding="utf-8") as log:
        published = json.load(log)
    if published.pop("result", None) != str(source) or published != report:
        raise ValueError(f"catalogue chunk {chunk} report differs from the child result")
    return data, report


def latest_result(directory, plan_hash):
    result_path = directory / RESULT
    result = read(result_path) if result_path.exists() else None
    if result is not None and result.get("plan_sha256") != plan_hash:
        raise ValueError("catalogue programme result does not match its saved plan")
    receipts = sorted(directory.glob("CatalogueChunk*Receipt.json"))
    if not receipts:
        return result
    receipt = read(receipts[-1])
    index = receipt["chunk"]
    snapshot = receipt["catalogue_result"]
    selected_sha256 = receipt.get("case_selection_sha256")
    if (
        receipt.get("schema") != 1 or receipt.get("plan_sha256") != plan_hash
        or receipts[-1].name != f"CatalogueChunk{index:06}Receipt.json"
        or (snapshot is None and receipt["catalogue_result_sha256"] is not None)
        or (snapshot is not None and (
            snapshot != f"CatalogueChunk{index:06}.json"
            or sha256((directory / snapshot).read_bytes()) != receipt["catalogue_result_sha256"]
        ))
        or (selected_sha256 is not None and sha256(
            (directory / f"CatalogueChunk{index:06}Cases.json").read_bytes()
        ) != selected_sha256)
    ):
        raise ValueError("catalogue programme receipt or snapshot does not match its saved plan")
    if result is None or result.get("chunk", 0) < index:
        write_private(result_path, receipt)
        return receipt
    if result.get("chunk", 0) != index or any(
        result.get(key) != value for key, value in receipt.items() if key != "status"
    ):
        raise ValueError("catalogue programme result differs from its latest sealed receipt")
    if result.get("repair_waiting") and result["status"] == "blocked":
        return receipt
    if result["status"] != receipt["status"] and result["status"] not in {"paused", "stopped"}:
        raise ValueError("catalogue programme result has an inconsistent status")
    return result


def authoring_work_exhausted(report):
    samples = report.get("samples")
    return bool(samples) and all(
        sample.get("jobs") and all(job["state"] in TERMINAL_CASE_JOBS for job in sample["jobs"])
        for sample in samples.values()
    )


def chunk_report(directory, plan_hash, chunk, exit_code, elapsed, budget_reached):
    error = None
    try:
        data, report = child_report(directory, chunk, exit_code)
    except (OSError, ValueError, TypeError) as failure:
        data, report = None, {}
        error = str(failure)
    published_digest = sha256(data) if data is not None else None
    action = requested_action(directory)
    if report.get("status") not in {"paused", "coverage_incomplete", "completed"}:
        status = "failed"
    elif report["status"] == "completed":
        status = "completed"
    elif action is not None:
        status = {"pause": "paused", "stop": "stopped"}[action]
    elif budget_reached and report["status"] == "paused":
        status = "coverage_incomplete"
    else:
        status = report["status"]
    blocked_reason = None
    if status == "coverage_incomplete" and authoring_work_exhausted(report):
        status = "blocked"
        blocked_reason = "authoring jobs are settled with unresolved coverage"
    snapshot = None
    if data is not None:
        snapshot = f"CatalogueChunk{chunk:06}.json"
        write_new(directory / snapshot, data)
    gate_path = directory / f"CatalogueChunk{chunk:06}Cases.json"
    gate_data = gate_path.read_bytes() if gate_path.is_file() else None
    gate = json.loads(gate_data) if gate_data is not None else None
    record = {
        "schema": 1, "plan_sha256": plan_hash, "chunk": chunk, "status": status,
        "catalogue_status": report.get("status"), "catalogue_exit_code": exit_code,
        "elapsed_seconds": elapsed, "budget_reached": budget_reached,
        "catalogue_result": snapshot,
        "catalogue_result_sha256": published_digest,
        "progress_sha256": sha256(json.dumps(progress_signature(report), sort_keys=True).encode()),
        **({"blocked_reason": blocked_reason} if blocked_reason else {}),
        **({
            "case_limit": gate["case_limit"], "selected_cases": len(gate.get("cases", [])),
            "case_selection_sha256": sha256(gate_data),
        } if gate is not None else {}),
        **({"error": error} if error else {}),
    }
    return record


def repair_saved_chunk(root, directory, plan, record):
    profile = plan.get("codex_repair")
    if not profile or not record or not record.get("catalogue_result_sha256"):
        return None
    from GapRepair.Run import process
    try:
        result = process(
            root, directory / record["catalogue_result"], record["catalogue_result_sha256"],
            profile, directory / "CodexRepair", plan["source_revision"], lambda: requested_action(directory),
            store=directory / "Catalogue" / "Store",
        )
    except InterruptedError:
        action = requested_action(directory)
        if action is None:
            raise
        state = {**record, "status": "stopped" if action == "stop" else "paused"}
    else:
        if result["offline_finished"]:
            write_private(directory / RESULT, record)
            return None
        state = {**record, "status": "blocked", "repair_waiting": True,
                 "repair_report": str(directory / "CodexRepair" / "Result.json")}
    write_private(directory / RESULT, state)
    return state


def main(root, directory, seconds, arguments, resume, pause, stop, *, chunk_cases=60, native_defaults=False, repair=None):
    root = Path(root).resolve(strict=True)
    directory = Path(directory).resolve()
    plan_path = directory / PLAN
    result_path = directory / RESULT
    request_path = directory / REQUEST
    if not (pause or stop) and not 1 <= seconds <= 3600:
        raise ValueError("chunk targets must leave time for native work to drain: expected 1-3600 seconds")
    if not 1 <= chunk_cases <= 60:
        raise ValueError("native catalogue chunk case limit must be between 1 and 60")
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
            if native_defaults:
                from EncoderRoundTrip.ProgrammeNative import native_arguments
                arguments = native_arguments(directory, arguments)
            plan = {
                "schema": 1, "source_revision": revision(root), "source_root": str(root),
                "work_kind": "catalogue", "chunk_seconds": seconds, "chunk_cases": chunk_cases,
                "arguments": arguments,
                "invocation_directory": str(Path.cwd()),
            }
            if repair is not None:
                plan["codex_repair"] = repair
            write_private(plan_path, plan)
        plan_bytes = plan_path.read_bytes()
        plan = json.loads(plan_bytes)
        if not (pause or stop) and not 1 <= plan["chunk_seconds"] <= 3600:
            raise ValueError("saved chunk target leaves insufficient native drain time")
        plan_hash = sha256(plan_bytes)
        if plan.get("schema") != 1 or plan.get("source_root") != str(root) or plan.get("source_revision") != revision(root):
            raise ValueError("catalogue programme requires its original pinned checkout")
        if resume and repair is not None:
            original = plan.get("codex_repair") or {}
            if not original or any(original[key] != repair[key] for key in ("image", "guidance", "modules")):
                raise ValueError("only the call limit may change when resuming an authorized repair programme")
            write_private(directory / "CodexRepairBudget.json", {"plan_sha256": plan_hash, "max_calls": repair["max_calls"]})
        budget_path = directory / "CodexRepairBudget.json"
        if plan.get("codex_repair") and budget_path.exists():
            budget = read(budget_path)
            if budget["plan_sha256"] != plan_hash:
                raise ValueError("repair budget belongs to a different plan")
            plan["codex_repair"]["max_calls"] = budget["max_calls"]
        if pause or stop:
            action = "stop" if stop else "pause"
            request(directory, action)
            catalogue = directory / "Catalogue"
            if catalogue.is_dir():
                write_private(catalogue / "CataloguePause.json", {"paused": True})
            return {
                "status": "stopping" if requested_action(directory) == "stop" else "pausing",
                "directory": str(directory),
            }
        previous = latest_result(directory, plan_hash)
        if previous is not None and previous.get("status") in {"completed", "stopped"}:
            return previous
        if requested_action(directory) == "stop":
            result = {**(previous or {}), "plan_sha256": plan_hash, "status": "stopped", "directory": str(directory)}
            write_private(result_path, result)
            return result
        request_path.unlink(missing_ok=True)
        if previous and plan.get("codex_repair"):
            waiting = repair_saved_chunk(root, directory, plan, previous)
            if waiting:
                return waiting
            if previous["status"] == "blocked":
                return previous
        catalogue = directory / "Catalogue"
        saved = any((catalogue / name).is_file() for name in ("CatalogueRun.json", "AuthoringRun.json"))
        if catalogue.exists() and not saved:
            raise ValueError("catalogue preparation was interrupted before its ledger was saved")
        cmd_args = ["--resume"] if saved else plan["arguments"]
        case_limit = plan.get("chunk_cases", 60) if "--author-samples" in plan["arguments"] else None
        chunk = 1 + max(
            (int(path.stem.removeprefix("CatalogueChunk").removesuffix("Cases"))
             for pattern in ("CatalogueChunk*.log", "CatalogueChunk*Cases.json")
             for path in directory.glob(pattern)),
            default=0,
        )
        while requested_action(directory) is None:
            if revision(root) != plan["source_revision"]:
                raise ValueError("catalogue programme checkout changed during execution")
            print(f"solidworks catalogue chunk {chunk} started", file=sys.stderr, flush=True)
            exit_code, elapsed, budget_reached = run_chunk(
                root, directory, plan["chunk_seconds"], cmd_args, chunk,
                plan["invocation_directory"], case_limit,
            )
            record = chunk_report(directory, plan_hash, chunk, exit_code, elapsed, budget_reached)
            if (
                record["status"] == "coverage_incomplete" and previous
                and not budget_reached
                and record["progress_sha256"] == previous.get("progress_sha256")
            ):
                record["status"] = "blocked"
            record["directory"] = str(directory)
            write_new(directory / f"CatalogueChunk{chunk:06}Receipt.json", (json.dumps(record, sort_keys=True) + "\n").encode())
            write_private(result_path, record)
            print(f"solidworks catalogue chunk {chunk} {record['status']}", file=sys.stderr, flush=True)
            if record["status"] in {"coverage_incomplete", "blocked"} and not requested_action(directory):
                waiting = repair_saved_chunk(root, directory, plan, record)
                if waiting:
                    return waiting
            if record["status"] != "coverage_incomplete":
                return record
            previous = record
            cmd_args = ["--resume"]
            chunk += 1
        action = requested_action(directory)
        result = {**(previous or {}), "plan_sha256": plan_hash, "status": "stopped" if action == "stop" else "paused", "directory": str(directory)}
        write_private(result_path, result)
        return result
    finally:
        if not (pause or stop):
            os.close(descriptor)
