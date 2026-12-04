from pathlib import Path
import secrets
import subprocess
import sys
import time
import tempfile
from threading import Lock

from NativeAcceptance.Records import FileHash, ReadJson, WriteJson


def executable():
    import winreg

    clsid = winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, r"SldWorks.Application\CLSID")
    path = Path(
        winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, "CLSID\\" + clsid + r"\LocalServer32").strip('"')
    ).resolve(strict=True)
    if path.name.lower() != "sldworks.exe":
        raise ValueError("unexpected registered executable")
    return path


class DesktopSession:
    def __init__(self, directory, attempts, launch_offset=0.0, keep_ready=False):
        self.directory = directory
        self.attempts = attempts
        self.exe = executable()
        self.launch_offset = launch_offset
        self.launch_lock = Lock()
        self.next_launch = 0.0
        self.keep_ready = keep_ready
        self.resident_lock = Lock()
        self.resident = None
        self.resident_attempt = 0

    def stop_resident(self):
        if self.resident is None:
            return
        cad, folder, life, worker = self.resident
        try:
            if worker is not None:
                worker.stdin.close()
                try:
                    worker.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    worker.kill()
                    worker.wait(timeout=15)
                life["worker_exit_code"] = worker.returncode
        finally:
            if cad.poll() is None:
                cad.kill()
                life["forced_stop"] = True
            life.update(ended=time.time(), exit_code=cad.wait(timeout=30))
            WriteJson(folder / "Lifetime.json", life)
            self.resident = None

    def ensure_ready(self):
        if not self.keep_ready:
            return
        with self.resident_lock:
            if (
                self.resident is not None
                and self.resident[0].poll() is None
                and self.resident[3].poll() is None
            ):
                return
            self.stop_resident()
            while self.resident_attempt < self.attempts:
                self.resident_attempt += 1
                folder = Path(tempfile.mkdtemp(prefix="standby-", dir=self.directory))
                nonce = secrets.token_hex(24)
                WriteJson(folder / "Request.json", {"operation": "standby", "nonce": nonce})
                started, cad = self.launch()
                life = {
                    "pid": cad.pid,
                    "started": started,
                    "operation": "standby",
                    "attempt": self.resident_attempt,
                }
                self.resident = cad, folder, life, None
                ready = False
                try:
                    with (folder / "Worker.log").open("xb") as log:
                        worker = subprocess.Popen(
                            [
                                sys.executable,
                                "-B",
                                str(Path(__file__).with_name("DesktopWorker.py")),
                                str(folder),
                                str(cad.pid),
                            ],
                            stdin=subprocess.PIPE,
                            stdout=log,
                            stderr=subprocess.STDOUT,
                        )
                    self.resident = cad, folder, life, worker
                    deadline = time.monotonic() + 70
                    marker = folder / "Ready.json"
                    while worker.poll() is None and cad.poll() is None and time.monotonic() < deadline:
                        if marker.exists():
                            record = ReadJson(marker)
                            if record != {"pid": cad.pid, "nonce": nonce, "documents": 0}:
                                raise ValueError("standby ownership or initial document count differs")
                            life["ready"] = time.time()
                            ready = True
                            return
                        time.sleep(0.1)
                    failure = ReadJson(folder / "Failure.json") if (folder / "Failure.json").exists() else {}
                    life.update(worker_failure=failure, timed_out=time.monotonic() >= deadline)
                    if cad.poll() is None and not life["timed_out"] and not failure.get("retryable"):
                        raise RuntimeError(f"standby could not establish ownership; inspect {folder}")
                finally:
                    if not ready:
                        self.stop_resident()
            raise RuntimeError("standby instance exhausted its startup or replacement attempts")

    def __enter__(self):
        self.ensure_ready()
        return self

    def __exit__(self, *_):
        self.stop_resident()

    def launch(self):
        hidden = subprocess.STARTUPINFO()
        hidden.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        with self.launch_lock:
            delay = self.next_launch - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            self.next_launch = time.monotonic() + self.launch_offset
            started = time.time()
            return started, subprocess.Popen([str(self.exe)], cwd=self.exe.parent, startupinfo=hidden)

    def run(self, request, payload=None, reopen_inputs=()):
        for retry in range(self.attempts):
            self.ensure_ready()
            folder = Path(tempfile.mkdtemp(prefix="session-", dir=self.directory))
            token = secrets.token_hex(24)
            if payload is not None:
                (folder / "source.SLDPRT").write_bytes(payload)
            for item, content in zip(
                request.get("items", []) if reopen_inputs else [], reopen_inputs, strict=True
            ):
                (folder / item["source"]).write_bytes(content)
            WriteJson(folder / "Request.json", {**request, "nonce": token})
            start, cad = self.launch()
            worker = None
            record = {
                "pid": cad.pid,
                "started": start,
                "attempt": retry + 1,
                "operation": request["operation"],
            }
            try:
                with (folder / "Worker.log").open("xb") as log:
                    worker = subprocess.Popen(
                        [
                            sys.executable,
                            "-B",
                            str(Path(__file__).with_name("DesktopWorker.py")),
                            str(folder),
                            str(cad.pid),
                        ],
                        stdout=log,
                        stderr=subprocess.STDOUT,
                    )
                    limit = time.monotonic() + 180 + 15 * len(request.get("items", []))
                    while worker.poll() is None and cad.poll() is None and time.monotonic() < limit:
                        time.sleep(0.1)
                    native_exited = cad.poll() is not None
                    worker_code = worker.poll()
                    worker_crashed = worker_code is not None and (worker_code & 0xC0000000) == 0xC0000000
                    failure = ReadJson(folder / "Failure.json") if (folder / "Failure.json").exists() else {}
                    retryable = (
                        native_exited
                        or worker_crashed
                        or failure.get("retryable", False)
                        or time.monotonic() >= limit
                    )
                    if retryable:
                        record.update(
                            unexpected_native_exit=native_exited,
                            native_exit_code=cad.returncode,
                            worker_exit_code=worker_code,
                            worker_failure=failure,
                            timed_out=time.monotonic() >= limit,
                        )
                    elif worker_code != 0:
                        raise RuntimeError(f"owned session incomplete; inspect {folder}")
                    else:
                        result = ReadJson(folder / "Worker.json")
                        if result["nonce"] != token or result["pid"] != cad.pid:
                            raise ValueError("worker response identity mismatch")
            finally:
                try:
                    if worker is not None and worker.poll() is None:
                        worker.kill()
                        worker.wait(timeout=15)
                finally:
                    if cad.poll() is None:
                        cad.kill()
                        record["forced_stop"] = True
                    record.update(exit_code=cad.wait(timeout=30), ended=time.time())
                    WriteJson(folder / "Lifetime.json", record)
            if retryable:
                continue
            if not record.get("forced_stop"):
                raise ValueError("did not observe the owned batch termination")
            if payload is not None and FileHash(folder / "source.SLDPRT") != request["source_sha256"]:
                raise ValueError("native measurement changed its source")
            if payload is not None:
                result["source_sha256"] = request["source_sha256"]
            for item in request["items"] if reopen_inputs else ():
                if FileHash(folder / item["source"]) != item["source_sha256"]:
                    raise ValueError("native reopen changed its input")
            return folder, {
                **result,
                "process_lifetime": record,
                "documents_after": 0,
                "document_count_basis": "owned_process_terminated",
            }
        raise RuntimeError(f"native infrastructure retry limit reached at {folder}")

    def measure(self, application, availability, payload, suffix, role, configuration=None):
        import hashlib

        if application != "solidworks" or suffix != ".SLDPRT":
            raise ValueError("unsupported desktop measurement")
        yield self.run(
            {
                "operation": "measure",
                "source": "source.SLDPRT",
                "source_sha256": hashlib.sha256(payload).hexdigest(),
                "role": role,
                "configuration": configuration,
            },
            payload,
        )
