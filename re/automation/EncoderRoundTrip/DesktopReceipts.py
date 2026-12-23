import json
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    sys.path[:0] = [str(root / name) for name in ("re/automation", "re", "src")]

from ApplicationWorkers.ApplicationProtocol import write_new
from EncoderRoundTrip.Artifacts import RECORD_LIMIT, digest
from EncoderRoundTrip.Pipeline import ROLES
from EncoderRoundTrip.Receipts import validate_attachment_pair
from NativeAcceptance.Records import ReadBytes, WriteJson


class ReceiptReplayError(ValueError):
    pass


def replay(trial):
    try:
        measurements = {role: trial / (role + "-measurement.json") for role in ROLES}
        validated = validate_attachment_pair(trial / "Writer", measurements)
    except Exception as error:
        role = getattr(error, "role", None)
        messages = []
        while error is not None:
            messages.append({"type": type(error).__name__, "message": str(error)[:2048]})
            error = error.__cause__
        print(json.dumps({"status": "failed", "role": role, "errors": messages}))
        return 1
    attachments = {role: value[2] for role, value in validated.items()}
    print(json.dumps({"status": "passed", "attachments": attachments}, allow_nan=False))
    return 0


def attach_desktop_receipts(trial):
    try:
        child = subprocess.run(
            [sys.executable, "-B", str(Path(__file__).resolve()), str(trial)],
            capture_output=True,
            timeout=120,
        )
        record = json.loads(child.stdout)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        WriteJson(trial / "ReceiptReplay.json", {"status": "failed", "type": type(error).__name__, "error": str(error)})
        raise ReceiptReplayError("isolated receipt validation did not return a result") from error
    WriteJson(trial / "ReceiptReplay.json", {**record, "worker_exit": child.returncode})
    if child.returncode or record.get("status") != "passed":
        details = record.get("errors", [{}])[-1]
        raise ReceiptReplayError(details.get("message", "isolated receipt validation failed"))

    try:
        attachments = record["attachments"]
        publication = []
        for role in ROLES:
            evidence = attachments[role]
            content = ReadBytes(trial / (role + "-measurement.json"), RECORD_LIMIT)
            receipt = evidence["receipt"]
            if receipt != {"path": role + "-receipt.json", "sha256": digest(content), "bytes": len(content)}:
                raise ValueError(f"{role} measurement changed after isolated receipt validation")
            publication.append((trial / "Writer" / receipt["path"], content))

        created = []
        try:
            for path, content in publication:
                write_new(path, content)
                created.append(path)
            for role in ROLES:
                path = trial / (role + "-attachment.json")
                WriteJson(path, attachments[role])
                created.append(path)
        except Exception:
            for path in reversed(created):
                path.unlink()
            raise
    except (KeyError, OSError, TypeError, ValueError) as error:
        WriteJson(trial / "ReceiptReplay.json", {"status": "failed", "type": type(error).__name__, "error": str(error)})
        raise ReceiptReplayError("isolated receipt publication failed") from error


if __name__ == "__main__":
    sys.exit(replay(Path(sys.argv[1])))
