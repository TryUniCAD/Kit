# Class identity bytes key finished gaps

## Expectation

A change to `ClassIdentity.py` that keeps its results looks safe for finished gap work.

## Actual behavior

`GapRanking.py` hashes the bytes of `ClassIdentity.py` into every ranking, and `GapProgress.py` puts that hash in each job identity.
Retained rules also pin the file.
Any edit therefore repeats every finished gap job and invalidates those rule records.

## Workaround

Put new reading code in a separate module that imports `ClassIdentity.py`, as `RecordClasses.py` does.
Change `ClassIdentity.py` only when its results must change.

[Offline decision worker](../../../Changes/Research/Working/Offline/OfflineDecisionWorker.md)
