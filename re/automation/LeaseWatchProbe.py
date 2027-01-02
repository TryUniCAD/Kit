import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


# an idle supervisor must report a delayed pass and shut down its observer even when the log is unavailable
def check_supervisor(directory, blocked):
    from contextlib import redirect_stdout
    from functools import partial
    from io import StringIO
    from time import sleep
    from unittest.mock import patch

    import Supervisor
    from LeaseWatch import LeaseWatch
    from tests.Research.SupervisorClient import SessionHost

    directory.mkdir()
    host = SessionHost(directory, {"inference": 1}, {"fixture.decode": "inference"})
    owner = Supervisor.Supervisor(Supervisor.read_config(host.ConfigFile), True)
    log = owner.state / "lease-watch.jsonl"
    if blocked:
        log.mkdir(parents=True)
    passes = []
    pauses = owner.pauses

    def delayed():
        passes.append(owner.lease_watch.last)
        if len(passes) == 1:
            sleep(0.45)
        else:
            owner.shutdown(None, None)
        return pauses()

    events = StringIO()
    try:
        with (
            patch.object(Supervisor, "LeaseWatch", partial(LeaseWatch, interval=0.03, threshold=0.12)),
            patch.object(owner, "pauses", delayed),
            redirect_stdout(events),
        ):
            result = owner.run(None, 10)
    finally:
        for descriptor in owner.locks:
            os.close(descriptor)
    notices = [json.loads(line) for line in events.getvalue().splitlines()]
    assert sum(row["event"] == "lease_watch_unavailable" for row in notices) == int(blocked)
    assert "summary" in result
    assert len(set(passes)) > 1
    assert owner.lease_watch.stopped.is_set() and not owner.lease_watch.thread.is_alive()
    if blocked:
        assert owner.lease_watch.error is not None
    else:
        assert owner.lease_watch.error is None
        rows = [json.loads(line) for line in log.read_text().splitlines()]
        assert any(any(frame["function"] == "delayed" for frame in row["stack"]) for row in rows)


def run():
    with tempfile.TemporaryDirectory() as temporary:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
        check_supervisor(Path(temporary) / "Healthy", False)
        check_supervisor(Path(temporary) / "Unavailable", True)
        output = Path(temporary) / "watch.jsonl"
        program = """
import subprocess,sys,time
from pathlib import Path
from LeaseWatch import LeaseWatch
watch = LeaseWatch(Path(sys.argv[1]), interval=0.05, threshold=0.15)
watch.start()
try:
    for _ in range(5):
        watch.progress()
        time.sleep(0.03)
    assert not Path(sys.argv[1]).exists()
    subprocess.run([sys.executable, '-c', 'import time; time.sleep(0.5)'], check=True)
    watch.progress()
finally:
    watch.close()
assert watch.error is None, watch.error
assert not watch.thread.is_alive()
"""
        subprocess.run(
            [sys.executable, "-c", program, str(output)],
            cwd=Path(__file__).parent,
            check=True,
            timeout=15,
        )
        records = [json.loads(line) for line in output.read_text().splitlines()]
        assert records
        assert all(record["event"] == "supervisor_loop_delayed" for record in records)
        assert all(record["monotonic_gap_seconds"] >= 0.15 for record in records)
        assert any(
            frame["function"] in ("wait", "_wait", "_communicate")
            for record in records for frame in record["stack"]
        )
        assert all(
            "/" not in frame["file"] and "\\" not in frame["file"]
            for record in records for frame in record["stack"]
        )
        print(json.dumps({"outcome": "passed", "delayed_samples": len(records)}))


if __name__ == "__main__":
    run()
