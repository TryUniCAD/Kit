import hashlib
from pathlib import Path
from time import monotonic, sleep, time
from uuid import uuid4

from InferenceSession import read_session
from Sessions import read_bounded, write_private


def request_session(directory, session):
    directory = Path(directory).resolve(strict=True)
    endpoint = read_bounded(directory / "Endpoint.json", 8192)
    session = Path(session).resolve(strict=True)
    packet, _ = read_session(session)
    seconds = min(1200, packet["stop_at"] - time())
    if seconds <= 0:
        raise ValueError("resident reader request deadline expired")
    name = f"{uuid4().hex}.json"
    request = directory / "Requests" / name
    response_path = directory / "Responses" / name
    write_private(request, {"session": str(session)})
    deadline = monotonic() + seconds
    while monotonic() < deadline:
        if response_path.is_file():
            try:
                response = read_bounded(response_path, 8192)
            finally:
                response_path.unlink(missing_ok=True)
            if response.get("status") != "ok":
                raise ValueError(response.get("error", "resident reader request failed"))
            if response.get("pid") != endpoint["pid"] or response.get("sdk_revision") != endpoint["sdk_revision"]:
                raise ValueError("resident reader response identity differs from its owned session")
            result = response["result"]
            if result.get("session") != str(session) or result.get("result_sha256") != hashlib.sha256((session / "result.json").read_bytes()).hexdigest():
                raise ValueError("resident inference result differs from its bound response")
            return result
        if (directory / "Stopped.json").exists():
            raise ValueError("resident reader owner stopped before completing the request")
        sleep(0.05)
    raise TimeoutError("resident reader request deadline expired")
