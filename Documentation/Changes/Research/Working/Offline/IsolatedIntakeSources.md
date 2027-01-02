# Isolate offline intake failures

AUTO-11 belongs to Codex after #1056. The watched intake sets isolate_sources
for content-addressed working parts only. A durable source marker binds the
original hash, runner, reader and reviewed roster before decoding. A source
exception or interrupted read leaves that input held across resume. Completed
reads clear their marker. Ordinary unsupported reads retain their part_read
investigation path.

Inspect Current.json under isolated for affected original names and the
ranking under unavailable for their hashes. All aliases remain visible for
exposure checks. Independent sources still use the same ranking, worker
budgets and capture controls. Any unavailable original blocks acceptance.
A changed source or reader produces a new binding. After investigating a
transient fault, retire the affected marker and cached batch under exclusive
intake ownership before retrying. Never reset exposure or call records.

Source review followed interruption and restart through the working runner,
ranking and final assessment. A shared storage, configuration, integrity or
exposure failure still holds the batch. No local process tests ran.
