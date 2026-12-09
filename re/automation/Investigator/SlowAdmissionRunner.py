import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Adapters import A03Adapter
from Investigator.Storage import record

original = A03Adapter.ClaimJob
original_fetch = A03Adapter.FetchInput
original_renew = A03Adapter.RenewLease


def claim(self, pool, worker, path):
    marker = self.store.parent / "SlowClaim.json"
    if pool == "decoder" and not marker.exists() and not any((self.store.parent/name).exists() for name in ('SlowFetchMode.json','SlowRenewMode.json')):
        record(marker, {"started": time.time(), "seconds": 16})
        time.sleep(16)
        record(self.store.parent / "SlowClaimEnded.json", {"ended": time.time()})
    return original(self, pool, worker, path)


A03Adapter.ClaimJob = claim


def fetch(self, sha256, target):
    marker=self.store.parent/'SlowClaim.json'
    calls=self.store.parent/'FetchCalls.json'
    from Investigator.Storage import read
    rows=read(calls) if calls.exists() else []
    record(calls,[*rows,sha256])
    if (self.store.parent/'SlowFetchMode.json').exists() and not marker.exists():
        record(marker,{'started':time.time(),'seconds':16})
        time.sleep(16)
        record(self.store.parent/'SlowClaimEnded.json',{'ended':time.time()})
    return original_fetch(self,sha256,target)


A03Adapter.FetchInput = fetch


def renew(self,path):
    from Investigator.Storage import read
    marker=self.store.parent/'SlowClaim.json'
    if (self.store.parent/'SlowRenewMode.json').exists() and not marker.exists() and read(path)['job']['id']=='slow-decoder':
        record(marker,{'started':time.time(),'seconds':16})
        time.sleep(16)
        record(self.store.parent/'SlowClaimEnded.json',{'ended':time.time()})
    return original_renew(self,path)


A03Adapter.RenewLease = renew
from Supervisor import main

if __name__ == "__main__":
    raise SystemExit(main())
