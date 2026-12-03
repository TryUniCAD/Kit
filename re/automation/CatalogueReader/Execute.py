import hashlib
import math
import os
from pathlib import Path
from time import time

from InferenceSession import read_session
from Sessions import read_bounded, write_private


def execute_session(root, scope, requested, state, identity):
    scope = Path(scope).resolve(strict=True)
    path = Path(requested)
    if not path.is_absolute() or path.resolve(strict=True) != path or not path.is_relative_to(scope):
        raise ValueError("resident inference session must remain inside its owned supervisor sessions")
    packet, _ = read_session(path)
    job = packet["job"]
    kind = job["kind"]
    options = job["options"]
    if not (
        kind == "inference.rescan" and options.get("source_format") == "solidworks.sldprt"
        or kind == "catalogue.decode" and options == {"application": "solidworks"}
    ):
        raise ValueError("resident reader accepts scheduled SOLIDWORKS decoder jobs only")
    deadline = packet.get("stop_at")
    if type(deadline) not in (int, float) or not math.isfinite(deadline) or deadline <= time():
        raise ValueError("resident inference session deadline expired")
    target = path / "result.json"
    if target.exists() or target.is_symlink():
        raise ValueError("resident inference session already has a result")
    state.check()
    try:
        if kind == "inference.rescan":
            from InferenceRunner import run

            run(path)
        else:
            from InferenceGrid.Authoring.DecodeWorker import RunDecode

            RunDecode(path)
        state.check()
        if time() >= deadline:
            raise ValueError("resident inference session deadline expired before publication")
        result = read_bounded(target)
        result["records"]["reader_session"] = {
            "pid": os.getpid(),
            "reader_initializations": state.reader_initializations,
            "sdk_revision": state.state[2],
            "request_id": identity,
        }
        write_private(target, result)
        return {"session": str(path), "result_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
    except BaseException:
        target.unlink(missing_ok=True)
        raise
