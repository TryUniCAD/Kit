# Preparation can leave a stale catalogue result

A worker may exit after ledger progress while the preparation result still occupies the catalogue output path. A synthetic exit 1 with an unchanged queued file reproduced this situation. An existing file and a positive completed count were insufficient to identify a new return.

Retain the pre-admission digest, require fresh bytes and check the producer status against its exit code. Save the verified counts and digest together before promotion. An admission without that checkpoint needs owner review even if a plausible result exists.
