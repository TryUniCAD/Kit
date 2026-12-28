# Offset retained sheets need full graph equality

## Expectation

The selected-face, extrusion-tool, region and sketch consumers exhaust all saved passive roots.

## Actual behavior

The exposed edited offset retains a fifth root under the original sketch passive identity. It has no current consumer. Its 34 records are disjoint from the four active roles and equal the current sketch graph after rebasing typed references. Four active closures cover 194 records; the retained closure accounts for the remaining 34 records after the ASM header.

## Workaround

Prove every active consumer, complete reciprocal closure and exact snapshot coverage first. Accept the retained root only when its whole typed graph equals the independently checked current sketch. Geometry or attribute equality alone is insufficient. Count active source tags separately after the duplicate proof, so the existing active multiplicity guard stays unchanged.

The actual edited archive retains an unexplained two-byte ACT tail and remains strictly refused. Do not remove that guard to exercise the downstream rule. Use a valid framed baseline mutation for public SDK and CLI acceptance tests; label any in-memory tail isolation as an unproven research assumption.

See the [change and evidence](../../../../../Changes/Fusion/History/FusionOffsetRetainedSheetClosure.md).
