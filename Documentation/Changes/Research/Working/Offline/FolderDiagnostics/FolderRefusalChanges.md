# Compare refusal details by source

Use the [decision comparison command](CompareDecisionPair.md) with the same
six pinned inputs. For `read_folder_record`, inspect
`observed.refusal_diagnostics_changed` alongside `observed.finding_changed`.
The first flag tracks the complete refusal record for each source. The second
tracks the worker's finding. Either can change independently.

`observed.refusal_diagnostic_changes` contains only the changed sources.
Each key is a source SHA-256. Its `before_sha256` and `after_sha256` are
the digests of the canonical JSON refusal rows, including any nested manager
replay. A null value means that side had no refusal for the source. Read the
original rows under `observed.refused` to see what changed.

The comparison first accounts for every source against the manifest. Row
order alone cannot change the new flag. A cleared refusal means the other
attempt recorded a complete read. It does not establish a repaired part.
Other decision types retain their existing report shape.

## Verification

The Windows [process exercise](CheckDecisionComparison.md) distinguished
unchanged, updated and cleared refusals. Four additional comparisons used
the original bytes of synthetic scheduler decisions, manifests and results.
All 24 inputs retained their recorded digests. One pair changed two manager
diagnostics with an unchanged finding. Each of the other three pairs
cleared three refusals and changed the finding. Removing the two new fields
reproduced every previous report as parsed JSON.

The manager exercise used SDK-generated containers. The three other pairs
used fixture readers or call adapters. Neither repair nor closure received
credit. No original part or unseen case was tested.
