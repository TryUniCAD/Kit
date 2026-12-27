# Direction reservation before desktop admission

The fixture owner reserves its budget before the child takes the shared
desktop mutex. A busy desktop can therefore leave a ledger even though no
part was authored.

The [direction fixture owner](../../../Changes/Research/DirectionComparison/DirectionFixtureOwner.md)
archives the reservation as busy only after exit 73 for the first phase,
with the exact admission and plan, a single unstarted phase, no split
claim and no native artifacts. The owner moves the verified plan, admission
and optional pair of launcher logs into a private directory beside the
busy audit. Keep both. The output and claims directories must support
same-volume renames. Only retry with owner authorization after verifying
desktop availability and confirming that the output is empty.

Unexpected files, changed pins and archive conflicts keep the reservation.
Every ambiguous interruption and every possible native launch keeps its
charge. Never discard the ledger or clear a split claim to force a retry.

A synthetic process check observed a preserved busy audit without a split
claim. Changing the charged request instead kept the original reservation
and blocked redispatch.
