# Retain decision worker scheduling inputs

For an ordinary decision using an absolute path to `DecisionWorker.py`, the scheduler writes `DecisionManifest.json` in the attempt directory before launching the worker. Use that file as the corresponding [comparison manifest](CompareDecisionPair.md). The scheduler reuses the command fingerprint and dependency digest from selection. It checks the job basis and worker pin first. A different existing manifest stops the attempt.

The original short-directory `identity.json` remains unchanged so older schedulers can still check it. There is no backfill for historical attempts. Manifest presence alone proves neither execution nor access to the original files. Keep the owner ledger and independently recorded evidence digests.

The Windows synthetic exercise preserved an existing job-only identity, stopped before claiming work when the stop marker was present, and compared two distinct scheduled workers through the published comparison command. Both returned unresolved findings. An unchanged wake created no new attempt or manifest write. The reader and parts were simulated.
