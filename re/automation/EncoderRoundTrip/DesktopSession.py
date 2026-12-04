from pathlib import Path
import secrets
import subprocess
import sys
import time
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
    def __init__(self, directory, attempts, launch_offset=0.0):
        self.directory = directory
        self.attempts = attempts
        self.exe = executable()
        self.launch_offset = launch_offset
        self.launch_lock = Lock()
        self.next_launch = 0.0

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
        import tempfile

        for retry in range(self.attempts):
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
            crashed = False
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
                    crashed = cad.poll() is not None and cad.returncode != 0
                    failure = ReadJson(folder / "Failure.json") if (folder / "Failure.json").exists() else {}
                    retryable = crashed or failure.get("retryable", False) or time.monotonic() >= limit
                    if retryable:
                        record.update(
                            crash_exit_code=cad.returncode,
                            worker_failure=failure,
                            timed_out=time.monotonic() >= limit,
                        )
                    elif cad.poll() is not None or worker.poll() != 0:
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
