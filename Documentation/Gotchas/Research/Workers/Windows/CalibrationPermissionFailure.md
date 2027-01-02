# Windows calibration permission failure

The rejection process control expects `child_did_not_complete` and independently verifies empty claims, sessions, and job membership.
On [candidate e3059891](https://github.com/TryUniCAD/Kit/actions/runs/44839678773/job/136645077140),
153 platform cases passed and the rejection control instead reported `measurement_or_supervision_error:PermissionError`.
The same control passed on the preceding combined candidate.
The failed log contains no traceback or native error code and does not establish the failing operation.

Retry complete candidate acceptance with the existing assertions intact after reviewing this evidence.
Do not reinterpret the measurement failure as an accepted decoder refusal.
A repeated failure requires additional bounded diagnostic evidence before selecting a code repair.

A later [candidate](https://github.com/TryUniCAD/Kit/actions/runs/53218060271/job/164802396059) recorded the same exception during `sample_worker_memory`.
The worker sampler now requests limited query and synchronization rights.
The [memory API](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-getprocessmemoryinfo)
supports limited query rights on current Windows. The sampler still checks job
membership and confirms exit on the opened handle before ignoring a failed sample.

The failure report records errno 13 without a Windows error code.
That is consistent with a sharing denial while opening the newly published
interpreter record. Treat a temporarily unreadable interpreter record as an
unavailable sample. Require verified job membership and process identity before
counting worker memory.
