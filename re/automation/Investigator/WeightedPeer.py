import json
import os
import sys
import time
from pathlib import Path
from tempfile import gettempdir

session = Path(sys.argv[1])
if Path(gettempdir()).resolve() != (session / "work").resolve() or Path(os.environ["KIT_SESSION"]) != session:
    raise ValueError("weighted peer does not own its private session")
packet = json.loads((session / "job.json").read_text())
options = packet["job"]["options"]
retry = options.get("retry_once") and packet["attempt"] == 1
if "overlap_directory" in options:
    rendezvous = Path(options["overlap_directory"])
    (rendezvous / f'{options["overlap_stage"]}-{options["overlap_peer"]}').touch()
    deadline = time.monotonic() + 50
    while not all(sum(1 for _ in rendezvous.glob(stage + "-*")) >= 2
                  for stage in ("native", "decoder", "resolver")):
        if time.monotonic() >= deadline:
            raise TimeoutError("two peers in each stage did not reach the overlap fixture")
        time.sleep(0.1)
else:
    time.sleep(0 if retry else options.get("hold_seconds", 12))
(session / "result.json").write_text(json.dumps({"outcome": "retry" if retry else "completed", "reason": "independently authored weighted protocol peer",
    "records": {"count": 1, "inputs": [], "tokenless": "lease_token" not in (session / "job.json").read_text()}}))
