# Keep original parts separate from blind depth controls

The frozen depth cycle now returns candidate models with an empty target map.
Use the existing working runner for target results. It applies the attested
reader after verifying the build, controls, frozen training model and
qualification proof. The raw cycle no longer projects before these checks.

The reader compares each working archive and its resolved feature stream
against both control cohorts using the bytes it will read. The control tokens
come from replay of the owner receipts. Existing proof files keep their
format. A match holds the affected original in the working runner.

A Windows process read the tracked P03 baseline with synthetic exclusion sets.
It rejected the exact archive and a resolved-only match independently. An
unrelated digest reached strict reading with an empty model roster. No blind
controls were opened. This does not establish a model gain, independent
validation or native acceptance.

See [resolved overlap](../../../../Gotchas/Research/Working/Rules/ResolvedControlOverlap.md).
