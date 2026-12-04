from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import re
from threading import Lock

from EncoderRoundTrip.DesktopSession import rejection_kind
from NativeAcceptance.DesktopProcessIdentity import confirmed_lifetime
from NativeAcceptance.Records import FileHash, ReadBytes, WriteJson
from NativeAcceptance.VerifyBatch import HealthyControl


def hex_pin(value, size):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{size}}}", value) is not None


def source_items(request):
    return request["items"] if "items" in request else [request]


def case_members(request):
    if "items" not in request:
        return {f"case:{request['cohort_case_index']}"}
    return {item["source"] for item in request["items"]}


def confirmed_failure_exit(lifetime):
    pid, started, ended = (lifetime.get(key) for key in ("pid", "started", "ended"))
    attached = lifetime.get("attached", started)
    if (
        lifetime.get("exit_observed") is not True or type(pid) is not int or pid < 1
        or type(lifetime.get("exit_code")) is not int
        or not all(type(value) in (float, int) and math.isfinite(value) for value in (started, attached, ended))
        or not started <= attached <= ended or started == ended
    ):
        raise ValueError("failed native attempt lacks an observed process exit")


def confirmed_retry(request, lifetime, failure):
    if lifetime.get("worker_failure") != (failure or {}):
        raise ValueError("retryable attempt does not bind the recorded worker failure")
    if failure:
        if rejection_kind(request, failure) or not (
            failure.get("retryable") is True or failure.get("sharing_violation") is True
        ):
            raise ValueError("failed native attempt is not a recorded transient")
        return
    worker_code = lifetime.get("worker_exit_code")
    worker_crashed = type(worker_code) is int and (worker_code & 0xC0000000) == 0xC0000000
    if lifetime.get("unexpected_native_exit") is not True and lifetime.get("timed_out") is not True and not worker_crashed:
        raise ValueError("retryable attempt lacks a recorded transient infrastructure fault")


class DesktopAttemptLedger:
    def __init__(self, path, *, campaign_directory, binding, create=False, expected_sha256=None):
        self.path = Path(path).absolute()
        self.directory = Path(campaign_directory).resolve(strict=True)
        self.lock = Lock()
        self.create = create
        if not self.path.parent.resolve(strict=True).is_relative_to(self.directory):
            raise ValueError("native attempt ledger path is outside the original campaign")
        if not isinstance(binding, dict) or not hex_pin(binding.get("source_revision"), 40) or not all(
            hex_pin(binding.get(key), 64) for key in ("source_inventory_sha256", "plan_sha256", "control_sha256")
        ):
            raise ValueError("native attempt ledger requires exact revision, inventory, plan and stock control pins")
        header = {"schema": 1, "binding": deepcopy(binding), "campaign": str(self.directory)}
        if create:
            if self.path.exists() or self.path.is_symlink() or expected_sha256 is not None:
                raise ValueError("native attempt ledger capture requires an unused ledger path")
            self.value = {**header, "attempts": []}
            WriteJson(self.path, self.value)
        else:
            encoded = ReadBytes(self.path, 16 * 1024 * 1024)
            if hashlib.sha256(encoded).hexdigest() != expected_sha256:
                raise ValueError("native attempt ledger does not match the explicitly supplied ledger SHA-256")
            self.value = json.loads(encoded)
            if {key: self.value.get(key) for key in header} != header:
                raise ValueError("native attempt ledger does not bind to this original campaign and cohort")

    def records(self):
        with self.lock:
            return tuple(deepcopy(self.value["attempts"]))

    def sha256(self):
        with self.lock:
            return FileHash(self.path)

    def folder(self, name):
        if not isinstance(name, str) or re.fullmatch(r"session-[a-z0-9_]+", name) is None:
            raise ValueError("native attempt session has an unsafe directory name")
        folder = self.directory / name
        if folder.resolve(strict=True) != folder or not folder.is_dir():
            raise ValueError("native attempt session escaped the original campaign")
        return folder

    def persist(self, attempts):
        value = {**self.value, "attempts": attempts}
        WriteJson(self.path, value)
        self.value = value

    def stock_before(self):
        return next((row for row in self.value["attempts"] if row["phase"] == "control-before" and row["status"] == "success"), None)

    def editor_outputs(self, request):
        editor_items = {}
        for row in self.value["attempts"]:
            if row["phase"] != "editor" or row["status"] != "success":
                continue
            original_request = row["request"]
            if "items" in original_request:
                for item in original_request["items"]:
                    match = re.fullmatch(r"Part(\d{4,})Source\.SLDPRT", item["source"])
                    if match is None:
                        raise ValueError("editor input has an unexpected case identity")
                    editor_items[int(match[1])] = row, item, Path(item["source"]).stem + "-edit-"
            else:
                editor_items[original_request["cohort_case_index"]] = row, original_request, "edit-"
        for item in request["items"]:
            match = re.fullmatch(r"Part(\d{4,})Edit(\d{2})\.SLDPRT", item["source"])
            if match is None or int(match[1]) not in editor_items:
                raise ValueError("reopen intent lacks a captured successful editor case")
            editor, original, prefix = editor_items[int(match[1])]
            name = f"{prefix}{int(match[2])}.SLDPRT"
            if editor["artifacts"].get(name) != item["source_sha256"] or original.get("configuration") != item.get("configuration"):
                raise ValueError("reopen intent differs from the original saved edit and configuration")
            yield editor

    def begin(self, request, folder, token, attempt):
        if not self.create:
            raise ValueError("retained native attempt ledgers are read-only")
        folder = Path(folder)
        if self.folder(folder.name) != folder.absolute() or not hex_pin(token, 48) or type(attempt) is not int or attempt < 1:
            raise ValueError("native launch intent does not bind a private session, nonce and attempt")
        operation = request["operation"]
        if operation not in ("measure", "edit", "reopen"):
            raise ValueError("native attempt operation is outside the verification cohort")
        single = operation == "measure"
        role = request["role"] if single else "candidate" if operation == "edit" else "control"
        if role not in ("candidate", "control") or single == ("items" in request):
            raise ValueError("native attempt has an invalid operation and role")
        if single and role == "candidate" and (type(request.get("cohort_case_index")) is not int or request["cohort_case_index"] < 0):
            raise ValueError("single editor launch intent requires the pinned case index")
        with self.lock:
            before = self.stock_before()
            phase = "editor" if role == "candidate" else "reopen" if not single else "control-after" if before else "control-before"
            if phase in ("editor", "reopen") and (before is None or not before["healthy"]):
                raise ValueError("native launch intent precedes its original healthy stock control")
            if phase.startswith("control-") and request["source_sha256"] != self.value["binding"]["control_sha256"]:
                raise ValueError("stock control launch intent differs from the original cohort pin")
            rows = self.value["attempts"]
            if phase in ("editor", "reopen") and any(row["phase"] == "control-after" for row in rows):
                raise ValueError("native case launch intent follows the closing stock control")
            if phase in ("editor", "reopen") and any(
                row["phase"] == phase and row["request"] != request
                and case_members(row["request"]) & case_members(request) for row in rows
            ):
                raise ValueError("native case was already scheduled under a different group identity")
            if any(row["nonce"] == token or row["session"] == folder.name for row in rows):
                raise ValueError("native launch intent reused its nonce or private session")
            prior = next((row for row in reversed(rows) if row["phase"] == phase and row["request"] == request), None)
            if (prior is None and attempt != 1) or (prior is not None and (prior["status"] != "retryable" or attempt != prior["attempt"] + 1)):
                raise ValueError("duplicate or unauthorized native attempt in the captured cohort")
            record = {
                "request": deepcopy(request), "session": folder.name, "nonce": token, "attempt": attempt,
                "phase": phase, "status": "intent",
            }
            artifacts = self.inputs(folder, record)
            if phase == "reopen":
                tuple(self.editor_outputs(request))
            record["artifacts"] = artifacts
            self.persist([*rows, record])
        return token

    def read_json(self, folder, filename, artifacts):
        data = ReadBytes(folder / filename, 16 * 1024 * 1024)
        artifacts[filename] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    def inputs(self, folder, row):
        request = row["request"]
        artifacts = {}
        staged = self.read_json(folder, "Request.json", artifacts)
        campaign = staged.pop("desktop_save_campaign", None)
        if (row["phase"] == "editor" and not hex_pin(campaign, 48)) or (row["phase"] != "editor" and campaign is not None):
            raise ValueError("native launch intent lacks the expected save campaign identity")
        if staged != {**request, "nonce": row["nonce"]}:
            raise ValueError("native launch intent differs from the exact staged request")
        items = source_items(request)
        if not items or len(items) > 32:
            raise ValueError("native launch intent has an invalid group size")
        for item in items:
            name, digest = item["source"], item["source_sha256"]
            if (
                re.fullmatch(r"[a-zA-Z0-9]+\.SLDPRT", name) is None or name in artifacts
                or not hex_pin(digest, 64) or item["role"] != ("candidate" if row["phase"] == "editor" else "control")
                or (item.get("configuration") is not None and not isinstance(item["configuration"], str))
            ):
                raise ValueError("native launch intent has an invalid input identity")
            artifacts[name] = FileHash(folder / name)
            if digest != artifacts[name]:
                raise ValueError("native input bytes differ from the staged launch intent")
        return artifacts

    def observe(self, folder, row):
        artifacts = self.inputs(folder, row)
        if any(artifacts.get(name) != digest for name, digest in row["artifacts"].items() if name in artifacts):
            raise ValueError("native attempt changed a staged launch artifact")
        life = self.read_json(folder, "Lifetime.json", artifacts)
        if life["operation"] != row["request"]["operation"] or life["attempt"] != row["attempt"]:
            raise ValueError("native lifetime does not bind the operation and attempt")
        if row["status"] == "success":
            confirmed_lifetime({"pid": life["pid"], "process_lifetime": life})
        else:
            confirmed_failure_exit(life)
        if row["status"] != "retryable" or "attached" in life:
            if "attached" not in life:
                raise ValueError("native terminal outcome lacks its timed attachment")
            attachment = self.read_json(folder, "Attached.json", artifacts)
            if attachment != {"pid": life["pid"], "nonce": row["nonce"]}:
                raise ValueError("native attachment differs from launch intent")
        if row["status"] != "success":
            failure = self.read_json(folder, "Failure.json", artifacts) if (folder / "Failure.json").exists() else None
            if row["status"] == "retryable":
                confirmed_retry(row["request"], life, failure)
            elif (
                failure is None or rejection_kind(row["request"], failure) is None
                or "worker_failure" in life and life["worker_failure"] != failure
            ):
                raise ValueError("native rejection lacks the original substantive failure record")
            return artifacts, failure, life

        if (folder / "Failure.json").exists():
            raise ValueError("successful native attempt also has a worker failure record")

        worker = self.read_json(folder, "Worker.json", artifacts)
        items = source_items(row["request"])
        if worker["pid"] != life["pid"] or worker["nonce"] != row["nonce"] or worker["documents_at_stop"] != len(items):
            raise ValueError("native worker result differs from the exact session or document count")
        single = row["request"]["operation"] == "measure"
        observations = [worker] if single else worker["observations"]
        builds = set()
        for item, observed in zip(items, observations, strict=True):
            if observed["application"] != "solidworks" or not isinstance(observed["build"], str) or not observed["build"]:
                raise ValueError("native worker result lacks the measured SOLIDWORKS build")
            if not single and (
                observed["group_source"] != item["source"] or observed["source_sha256"] != item["source_sha256"]
                or observed["requested_configuration"] != item.get("configuration")
            ):
                raise ValueError("native worker result differs from the requested case and configuration")
            builds.add(observed["build"])
            prefix = "edit-" if single else f"{Path(item['source']).stem}-edit-"
            for index, edit in enumerate(observed["edits"]):
                name = edit["saved"]
                if row["phase"] != "editor" or name in artifacts or name != f"{prefix}{index}.SLDPRT":
                    raise ValueError("native saved-edit output has an unexpected identity")
                artifacts[name] = FileHash(folder / name)
        if len(builds) != 1:
            raise ValueError("native group application build differs within one process")
        result = {**worker, "process_lifetime": life, "documents_after": 0, "document_count_basis": "owned_process_terminated"}
        if single:
            result["source_sha256"] = items[0]["source_sha256"]
        before = self.stock_before()
        if row["phase"] != "control-before" and (
            before is None or builds != {before["build"]} or before["ended"] > life["started"]
        ):
            raise ValueError("native completion lacks the matching original healthy stock control and build")
        if row["phase"] == "reopen" and any(
            editor["pid"] == life["pid"] or editor["nonce"] == row["nonce"] or editor["ended"] > life["started"]
            for editor in self.editor_outputs(row["request"])
        ):
            raise ValueError("reopen completion lacks an independent verifier process after the editor exit")
        return artifacts, result, life

    def finish(self, token, outcome, *, result=None, failure=None):
        if not self.create or outcome not in ("success", "retryable", "rejected"):
            raise ValueError("native attempt cannot finish with the requested outcome")
        with self.lock:
            rows = self.value["attempts"]
            index = next(index for index, row in enumerate(rows) if row["nonce"] == token)
            if rows[index]["status"] != "intent":
                raise ValueError("native attempt already has a terminal record")
            row = {**rows[index], "status": outcome}
            folder = self.folder(row["session"])
            artifacts, observed, lifetime = self.observe(folder, row)
            if outcome == "success" and observed != result or outcome == "rejected" and observed != failure:
                raise ValueError("native outcome is inconsistent with retained session evidence")
            row["artifacts"] = artifacts
            row["lifetime"] = lifetime
            if outcome == "success":
                row["build"] = observed["build"] if "build" in observed else observed["observations"][0]["build"]
                row["pid"] = observed["pid"]
                row["started"] = observed["process_lifetime"]["started"]
                row["ended"] = observed["process_lifetime"]["ended"]
                if row["phase"].startswith("control-"):
                    row["healthy"] = HealthyControl(observed)
            self.persist([*rows[:index], row, *rows[index + 1:]])

    def read(self, token):
        with self.lock:
            row = next(row for row in self.value["attempts"] if row["nonce"] == token)
            if row["status"] == "intent":
                raise ValueError("native attempt has an unconfirmed outcome")
            folder = self.folder(row["session"])
            artifacts, observed, lifetime = self.observe(folder, row)
            if artifacts != row["artifacts"] or lifetime != row["lifetime"]:
                raise ValueError("native attempt artifacts differ from their durable pins")
            return folder, observed
