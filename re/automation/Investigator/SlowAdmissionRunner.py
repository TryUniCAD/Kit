import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Adapters import A03Adapter
from Investigator.Storage import record

original = A03Adapter.ClaimJob


def claim(self, pool, worker, path):
    marker = self.store.parent / "SlowClaim.json"
    if pool == "decoder" and not marker.exists():
        record(marker, {"started": time.time(), "seconds": 16})
        time.sleep(16)
        record(self.store.parent / "SlowClaimEnded.json", {"ended": time.time()})
    return original(self, pool, worker, path)


A03Adapter.ClaimJob = claim
from Supervisor import main

if __name__ == "__main__":
    raise SystemExit(main())
