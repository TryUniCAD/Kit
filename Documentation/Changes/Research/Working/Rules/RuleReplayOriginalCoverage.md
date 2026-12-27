# Rule replay coverage across original parts

The offline rule worker tries up to five unchanged originals from the ranked usable source set.
It selects distinct source hashes in sorted order and continues after each per-source result.
The existing supervisor timeout applies to the whole job.

The worker reports `completed` only when replay closes the selected gap on every ranked usable original.
An open gap, refused replay, missing source, or source skipped by the cap leaves the job at `waiting_evidence`.
Use `--source PART` to replay only that original. Other ranked usable originals remain outstanding.

Open `OriginalReplays.json` in the job directory to inspect the ranked source hashes, replay scope, and per-source results.
The worker result pins the report and the evidence collected for each replay.
Completion applies to the ranked usable sources at the recorded reader revision.
The original's strict reread and the frozen rule still require their existing evidence checks.

See the [unattended gap configuration](../UnattendedGapCycle.md#configuration) and the [individual replay command](../RuleReplayOnOriginalParts.md).

## Verification

A Windows Python 3.14.6 smoke run exercised the worker CLI with a synthetic strict reader and rule gate.
The worker launched replay processes and the queue verifier accepted their result records and evidence pins.
Two closures completed. A refusal between two closures, an open replay, a missing source, and an explicit subset each held.
A six-source run invoked five replays and held the sixth outstanding.
Live, held-out, and native acceptance remain unverified.
