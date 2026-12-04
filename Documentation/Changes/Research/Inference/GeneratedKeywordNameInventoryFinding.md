# Generated keyword name inventory finding

## Behavior

This documentation records why a reader-only `Exploded Views 19` label appears in an accepted SOLIDWORKS capture replay.
The source keyword name is empty. The reader generates the label from the keyword type and object id.
No decoder, capture, or qualification behavior changes.

## Use and limitations

Use the [finding](../../../../re/solidworks/CatalogueEvidence/GeneratedKeywordName.md) to identify the bound artifacts and unresolved inventory question.
The [reader gotcha](../../../Gotchas/Conversion/Solidworks/Readers/GeneratedKeywordNamesDifferFromNativeNames.md) explains how to interpret generated labels.
The discrepancy remains unresolved. It does not establish a capture omission or justify deleting source metadata.

## Verification

Inspected the accepted replay and its native report on 2026-12-04.
Verified the bundle and source SHA-256 values before an offline strict public-reader inspection with Python 3.14.6.
The reader returned 26 timeline nodes. The bound native observation contains 25 nodes.
The unmatched label belongs to keyword object 19, whose retained `Name` attribute is empty.
No native application was started, no output acceptance was claimed, and no tests were run for this documentation change.
