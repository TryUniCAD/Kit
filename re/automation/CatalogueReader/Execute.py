import hashlib
import os
from pathlib import Path
from uuid import uuid4

from CatalogueReader.Claim import ReaderClaim
from InferenceSession import read_session
from Sessions import read_bounded, write_private


def execute_session(root, scope, requested, state, identity):
    scope = Path(scope).resolve(strict=True)
    path = Path(requested)
    if not path.is_absolute() or path.resolve(strict=True) != path or not path.is_relative_to(scope):
        raise ValueError("resident inference session must remain inside its owned supervisor sessions")
    packet, execution = read_session(path)
    job = packet["job"]
    kind = job["kind"]
    options = job["options"]
    if not (
        kind == "inference.rescan" and options.get("source_format") == "solidworks.sldprt"
        or kind == "catalogue.decode" and options == {"application": "solidworks"}
    ):
        raise ValueError("resident reader accepts scheduled SOLIDWORKS decoder jobs only")
    claim = ReaderClaim(scope, path, packet)
    target = path / "result.json"
    if target.exists() or target.is_symlink():
        raise ValueError("resident inference session already has a result")
    state.check()
    claim.check()
    staged = path / f".resident-{uuid4().hex}.json"
    try:
        if kind == "inference.rescan":
            from InferenceRunner import run_member

            run_member(path, packet, execution, result_path=staged)
        else:
            from InferenceGrid.Authoring.DecodeWorker import RunDecode

            RunDecode(path, staged)
        state.check()
        claim.check()
        result = read_bounded(staged)
        result["records"]["reader_session"] = {
            "pid": os.getpid(),
            "reader_initializations": state.reader_initializations,
            "sdk_revision": state.state[2],
            "request_id": identity,
        }
        write_private(staged, result)
        digest = hashlib.sha256(staged.read_bytes()).hexdigest()
        claim.check()
        os.replace(staged, target)
        return {"session": str(path), "result_sha256": digest}
    finally:
        staged.unlink(missing_ok=True)
