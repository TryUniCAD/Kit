from contextlib import contextmanager
from threading import Event, Thread
import time


@contextmanager
def keep_leases(supervisor):
    sessions = tuple(supervisor.running.values())
    stopped = Event()
    def service():
        while not stopped.wait(0.1):
            now = time.time()
            for session in sessions:
                if session.stop_reason is None and now >= session.next_renew:
                    session.renew(now)
    worker = Thread(target=service, name="admission-lease-service", daemon=True)
    worker.start()
    try:
        yield
    finally:
        stopped.set()
        worker.join()
