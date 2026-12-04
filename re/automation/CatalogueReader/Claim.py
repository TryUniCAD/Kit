import math
from pathlib import Path
from time import time

from Processes import process_start
from Sessions import read_bounded


class ClaimCancelled(ValueError):
    pass


class ReaderClaim:
    def __init__(self, scope, session, packet):
        relative = session.relative_to(scope)
        parts = relative.parts
        if not parts or parts[0] != packet["session"] or (
            len(parts) != 1
            and (len(parts) != 3 or parts[1] != "jobs" or parts[2] not in {f"{i:02d}" for i in range(20)})
        ):
            raise ValueError("resident reader requires a supervisor claim session")
        self.owner = scope / parts[0]
        self.pause = scope.parent / "pauses.json"
        self.deadline = packet["stop_at"]
        self.pool = packet["pool"]
        if type(self.deadline) not in (int, float) or not math.isfinite(self.deadline):
            raise ValueError("resident inference session deadline is invalid")
        descriptor = self.owner / "session.json"
        if descriptor.is_symlink() or not descriptor.is_file():
            raise ClaimCancelled("resident runner session has ended")
        record = read_bounded(descriptor)
        job = packet["job"]["id"]
        if (
            record["session"] != parts[0] or record["pool"] != self.pool
            or (len(parts) == 1 and (record["job_id"], record["attempt"]) != (job, packet["attempt"]))
            or (len(parts) == 3 and record["jobs"][int(parts[2])] != job)
        ):
            raise ValueError("resident reader session differs from its owned runner")
        self.pid = record["pid"]
        self.start = record["process_start"]
        if not isinstance(self.start, str) or not self.start:
            raise ValueError("resident runner identity is invalid")
        self.claim_path = Path(record["claim_file"])
        suffix = ".json" if len(parts) == 1 else ".group"
        if self.claim_path != scope.parent / "claims" / f"{parts[0]}{suffix}":
            raise ValueError("resident supervisor claim path differs from its runner")
        self.member = self.claim_path if len(parts) == 1 else self.claim_path / f"{parts[2]}.json"
        self.check()
        claim = read_bounded(self.member)
        if any(claim[key] != packet[key] for key in ("job", "generation", "attempt", "fingerprint")):
            raise ValueError("resident runner packet differs from the active controller claim")

    def check(self):
        if time() >= self.deadline:
            raise ClaimCancelled("resident inference session deadline expired")
        if self.pause.exists() and self.pool in read_bounded(self.pause).get("pools", {}):
            raise ClaimCancelled("resident inference pool is paused")
        if (
            not self.owner.is_dir() or self.claim_path.is_symlink()
            or self.member.is_symlink() or not self.member.is_file()
            or process_start(self.pid, live=True) != self.start
        ):
            raise ClaimCancelled("resident runner session has ended")
