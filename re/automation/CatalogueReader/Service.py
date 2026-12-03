from pathlib import Path
from threading import Event, Thread
from uuid import uuid4

from CatalogueReader.Config import configure_reader, uses_solidworks
from CatalogueReader.Budget import ReaderBudget
from InferenceSession import read_session
from Sessions import read_bounded, write_private
from SolidworksReadClient import SolidworksReadClient


class CatalogueReader:
    def __init__(self, directory, root, config):
        self.directory = Path(directory).resolve()
        self.root = Path(root).resolve()
        self.config = Path(config).resolve()
        self.client = None
        self.thread = None
        self.stop = Event()
        self.endpoint = None
        self.failures = []
        self.budget = None
        self.scope = None

    def __enter__(self):
        if not uses_solidworks(self.directory):
            return self
        self.endpoint = self.directory / "ReaderSessions" / uuid4().hex
        self.endpoint.mkdir(mode=0o700, parents=True)
        (self.endpoint / "Requests").mkdir(mode=0o700)
        self.config, scope, limits = configure_reader(self.config, self.endpoint)
        self.scope = scope.resolve()
        scope.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.client = SolidworksReadClient(self.root, inference_root=scope)
        try:
            self.client.__enter__()
            self.budget = ReaderBudget(self.client, limits)
            self.budget.start()
            write_private(self.endpoint / "Endpoint.json", self.client.ready)
            self.thread = Thread(target=self.serve, name="catalogue-reader", daemon=True)
            self.thread.start()
            return self
        except BaseException:
            if self.budget is not None:
                self.budget.close()
            self.client.close()
            raise

    def serve(self):
        requests = self.endpoint / "Requests"
        while not self.stop.is_set():
            for entry in sorted(requests.iterdir()):
                if self.stop.is_set():
                    break
                if entry.is_symlink() or not entry.is_dir() or entry.resolve() != entry:
                    continue
                request = entry / "Request.json"
                response = entry / "Response.json"
                if not request.is_file() or response.exists():
                    continue
                try:
                    value = read_bounded(request, 8192)
                    if set(value) != {"session"}:
                        raise ValueError("invalid resident catalogue request")
                    session = Path(value["session"])
                    if not session.is_absolute() or session.resolve(strict=True) != session or not session.is_relative_to(self.scope):
                        raise ValueError("resident request is outside the owned supervisor sessions")
                    packet, _ = read_session(session)
                    self.budget.select(packet["job"]["kind"])
                    result = self.client.inference(session)
                    self.budget.check()
                    value = {"status": "ok", "result": result}
                except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
                    self.failures.append(str(error)[:2048])
                    value = {"status": "error", "error": str(error)[:2048]}
                write_private(response, {**value, "pid": self.client.ready["pid"], "sdk_revision": self.client.ready["sdk_revision"]})
            self.stop.wait(0.05)

    def __exit__(self, kind, value, trace):
        if self.client is None:
            return
        self.stop.set()
        if kind is not None and self.client.process is not None:
            self.client.kill()
        if self.thread is not None:
            self.thread.join(timeout=5)
            if self.thread.is_alive():
                if self.client.process is not None:
                    self.client.kill()
                self.thread.join(timeout=10)
                if self.thread.is_alive():
                    raise RuntimeError("resident reader owner could not stop its request thread")
        self.budget.close()
        self.client.close()
        report = {**self.client.ready, "requests": self.client.requests, "returncode": self.client.returncode, "failures": self.failures, "directory": str(self.endpoint), "reader_peak_memory_bytes": self.budget.peak, "memory_limits_mib": self.budget.limits, "memory_failure": self.budget.failure}
        write_private(self.endpoint / "Stopped.json", report)
        write_private(self.directory / "SolidworksReaderSession.json", report)
        if kind is None and (self.client.returncode != 0 or self.failures or self.budget.failure):
            raise RuntimeError("resident reader lifetime failed; inspect SolidworksReaderSession.json")
