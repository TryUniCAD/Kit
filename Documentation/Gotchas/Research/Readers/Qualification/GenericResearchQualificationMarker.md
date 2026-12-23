# A generic qualification marker does not locate missing grammar

## Expectation

Each unresolved receipt entry can appear to identify a discovered decoding defect or a verified absence of source evidence.

## Actual behavior

`reader_evidence` unconditionally appends `independent_source_inventory_and_native_acceptance_unavailable` to every document.
It does not inspect saved API sidecars before adding the marker.
The 22 strict Fusion replay inputs each have that marker and also have saved API observations.
Seventeen ground-truth samples and five inspection samples are available for offline comparison.

## Workaround

Separate this generic qualification obligation from source-bound grammar, ownership and projection findings.
Inspect and hash-bind existing captures before declaring a live CAD connection necessary.
Preserve the marker until its actual qualification requirements have independent evidence.
Saved measurements do not establish complete source inventories or fresh native acceptance.

See [the reader implementation](../../../../../re/automation/ReaderEvidence.py), [Fusion ledger](../../../../../re/OfflinePartCorpusReplay/Semantics/FusionGaps.json) and [semantic backlog](../../../../Reference/Research/OfflinePartSemanticBacklog.md).
