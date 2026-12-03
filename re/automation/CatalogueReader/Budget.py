from threading import Event, Thread

from HostResources import group_memory


class ReaderBudget:
    def __init__(self, client, limits):
        self.client = client
        self.limits = limits
        self.limit = max(limits.values()) * 1048576
        self.peak = 0
        self.failure = None
        self.stop = Event()
        self.thread = Thread(target=self.monitor, name="catalogue-reader-memory", daemon=True)

    def start(self):
        self.sample(self.client.process)
        self.thread.start()

    def select(self, kind):
        self.limit = self.limits[kind] * 1048576
        self.check()

    def check(self):
        if self.failure is not None:
            raise RuntimeError(self.failure)

    def monitor(self):
        while not self.stop.is_set():
            process = self.client.process
            if process is None:
                return
            try:
                if process.poll() is not None:
                    return
                self.sample(process)
            except OSError as error:
                self.failure = str(error)
                self.client.kill()
                return
            self.stop.wait(0.2)

    def sample(self, process):
        memory = group_memory({process.pid}).get(process.pid)
        if memory is None:
            raise OSError("resident reader memory measurement is unavailable")
        self.peak = max(self.peak, memory)
        if memory > self.limit:
            raise OSError("resident reader exceeded its active controller runner memory limit")

    def close(self):
        self.stop.set()
        if self.thread.ident is None:
            return
        self.thread.join(timeout=15)
        if self.thread.is_alive():
            raise RuntimeError("resident memory observer did not stop")
