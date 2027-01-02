import hashlib
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
from sqlite3 import Error as DatabaseError
from threading import Event, Thread
from time import time

from Planning.Lease import project_lock
from Planning.Status.Api import credential
from Planning.Status.Category import decoder_category
from Planning.Status.Remote import metadata, read_rows, scan, write_rows
from Sessions import write_private
from StoreRead import read_store
from Records import digest


def snapshot(directory, stopped=False):
    plan_path = directory / "CataloguePlan.json"
    authoring = not plan_path.is_file()
    if authoring:
        plan_path = directory / "AuthoringPlan.json"
    if not plan_path.is_file():
        return None
    raw = plan_path.read_bytes()
    plan = json.loads(raw)
    jobs = {}
    submission_failures = set()
    if authoring:
        submissions = json.loads((directory / "AuthoringSubmissions.json").read_bytes())["submissions"]
        for submission in submissions:
            for sample in submission["samples"]:
                jobs[sample] = [*submission["capture"], submission["decode"]]
    else:
        phases_path = directory / "NativeHandoffResult.json"
        phases = json.loads(phases_path.read_bytes()).get("phases", {}) if phases_path.is_file() else {}
        for index, scope in enumerate(plan.get("scope_order", plan["scopes"]), 1):
            path = directory / f"Submission{index}.json"
            if path.is_file():
                receipt = json.loads(path.read_bytes())["receipt"]
                if receipt is None:
                    submission_failures.add(scope)
                jobs[scope] = [] if receipt is None else [row["id"] for row in receipt["jobs"]]
                jobs[scope].extend(phases.get(scope, {}).values())
    with read_store(directory / "Store/ledger.sqlite3", None, (4,), timeout=0.1) as store:
        states = {row["id"]: row["state"] for row in store.execute("SELECT id,state FROM jobs")}
    paused = (directory / "CataloguePause.json").exists()
    outcome_path = directory / "CatalogueResult.json"
    outcome = json.loads(outcome_path.read_bytes()) if outcome_path.is_file() else {}
    expected = plan.get("inputs_sha256") if authoring else digest(plan)
    if outcome.get("plan_sha256") != expected:
        outcome = {}
    result = {}
    for application, features in plan["features"].items():
        for identity, feature in features.items():
            if feature["status"] == "not_selected":
                continue
            keys = feature.get("samples", []) if authoring else [feature.get("scope")]
            job_ids = sorted({job for key in keys for job in jobs.get(key, [])})
            observed = sorted({states.get(job, "unknown") for job in job_ids}) or ["failed" if feature.get("scope") in submission_failures else feature["status"]]
            if set(observed) == {"completed"}:
                final = [outcome.get("samples", {}).get(sample, {}).get("status") for sample in keys] if authoring else [outcome.get("scopes", {}).get(feature.get("scope"), {}).get("status")]
                if any(state in {"failed", "rejected"} for state in final):
                    observed = ["failed"]
            status = decoder_category(observed, paused)
            if stopped and status == "In Progress":
                status = "Needs Triage"
            prefix = "sw:" if application == "solidworks" else "fusion:"
            scope_id = identity if identity.startswith(prefix) else prefix + identity
            result[scope_id] = {"Status": status, "States": observed, "Jobs": job_ids}
    return {"Run": str(directory), "Revision": plan["source_revision"], "PlanSha256": hashlib.sha256(raw).hexdigest(), "Stage": "capture/decode" if authoring else "decode", "Scopes": result}


class ProjectObserver:
    def __init__(self, directory, root):
        self.directory, self.root = directory, root
        self.stop = Event()
        self.thread = Thread(target=self.run, daemon=True)
        self.previous = None

    def record(self, stopped=False):
        value = snapshot(self.directory, stopped)
        if value is not None:
            write_private(self.directory / "ProjectStatusPending.json", value)
        return value

    def publish(self, value):
        project = json.loads((self.root / "Documentation/Planning/Project.json").read_bytes())["id"]
        token = credential(os.environ.get("KIT_PROJECT_TOKEN_FILE"))
        cache = Path.home() / ".cache/Kit/Projects" / project
        cache.mkdir(parents=True, exist_ok=True)
        with project_lock(project):
            fields = metadata(project, token)
            observations = cache / "Observations"
            observations.mkdir(exist_ok=True)
            run_id = hashlib.sha256(value["Run"].encode()).hexdigest()
            write_private(observations / (run_id + ".json"), {"Time": time(), "Stopped": self.stop.is_set(), "Observation": value})
            combined = {scope: dict(row) for scope, row in value["Scopes"].items()}
            for path in observations.glob("*.json"):
                other = json.loads(path.read_bytes())
                if path.stem == run_id or other["Stopped"] or time() - other["Time"] > 120:
                    continue
                for scope, row in other["Observation"]["Scopes"].items():
                    if scope in combined:
                        states = set(combined[scope]["States"]) | set(row["States"])
                        combined[scope]["Status"] = decoder_category(states)
            cache_path = cache / "Index.json"
            if cache_path.is_file():
                index = json.loads(cache_path.read_bytes())
                if index["Project"] != project:
                    raise ValueError("Project cache identity mismatch")
                rows = index["Items"]
            else:
                rows = scan(project, token, self.stop.is_set)
                write_private(cache_path, {"Project": project, "Items": rows})
            selected = {scope: rows[scope] for scope in value["Scopes"] if scope in rows}
            missing = sorted(set(value["Scopes"]) - selected.keys())
            changes, preserved = [], []
            for start in range(0, len(selected), 15):
                batch = list(selected.items())[start:start + 15]
                fresh = read_rows([row["id"] for _, row in batch], token)
                updates = []
                for scope, row in batch:
                    current = fresh[row["id"]]["fields"]
                    if current.get("Scope ID") != scope:
                        missing.append(scope)
                        continue
                    if current.get("Status") == "Done":
                        preserved.append(scope)
                        continue
                    observation = combined[scope]
                    evidence = {key: value[key] for key in ("Run", "Revision", "PlanSha256", "Stage")}
                    evidence["JobsSha256"] = digest(observation["Jobs"])
                    evidence["JobCount"] = len(observation["Jobs"])
                    evidence["StatusBoundary"] = "Decoder workflow only; feature semantics and native acceptance remain separate"
                    evidence_text = json.dumps(evidence, sort_keys=True, separators=(",", ":"))
                    if len(evidence_text) > 1024:
                        raise ValueError("Decoder evidence exceeds the project text limit; use a shorter run path")
                    desired = {"Status": observation["Status"], "Decoder state": ", ".join(observation["States"]), "Decoder evidence": evidence_text}
                    delta = {name: text for name, text in desired.items() if current.get(name) != text}
                    if delta:
                        updates.append((row["id"], delta))
                        changes.append(scope)
                write_rows(project, fields, updates, token)
            status = "pending_import" if missing else "synchronized"
            write_private(self.directory / "ProjectStatusSync.json", {"Project": project, "Observation": value, "Updated": changes, "PreservedDone": preserved, "MissingScopes": missing, "Status": status})
        if self.previous != status:
            print("kit: project categories synchronized" if not missing else "kit: project sync pending; some decoder scopes need project import", file=sys.stderr, flush=True)
        self.previous = status

    def synchronize(self, stopped=False):
        try:
            value = self.record(stopped=stopped)
            if value is not None:
                self.publish(value)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, DatabaseError, subprocess.SubprocessError):
            if self.previous != "pending":
                print("kit: project sync pending; decoder continues, inspect ProjectStatusPending.json and gh project access", file=sys.stderr, flush=True)
            self.previous = "pending"

    def run(self):
        while not self.stop.is_set():
            self.synchronize()
            self.stop.wait(30)
        self.synchronize(stopped=True)


@contextmanager
def observe_project(directory, root):
    if os.environ.get("KIT_PROJECT_SYNC", "1") == "0":
        yield
        return
    observer = ProjectObserver(directory, root)
    observer.thread.start()
    try:
        yield
    finally:
        observer.stop.set()
        try:
            observer.record(stopped=True)
        except (OSError, ValueError, KeyError, TypeError, DatabaseError):
            pass
        observer.thread.join(timeout=25)
        if observer.thread.is_alive():
            print("kit: final project sync remains pending for the next resume", file=sys.stderr, flush=True)


def observed_run(function):
    @wraps(function)
    def execute(directory, root, *args, **kwargs):
        with observe_project(directory, root):
            return function(directory, root, *args, **kwargs)
    return execute
