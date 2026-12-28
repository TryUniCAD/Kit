# ACT storage can grow past the previous bulk length

## Expectation

The [earlier ACT pairs](../ActComponentNameLengthChangesRetainedExtent.md) retained the previous physical length as the component name shortened.
Extending the same arithmetic to a longer name predicts a negative residual when the preceding stream has no spare bytes.

## Observation

The [separate comparison](../../../../../../re/Fusion/ActExtent/Evidence/Report.json) includes two length-preserving sanitized link sequences.
The root save changes the component name from 9 to 11 UTF-16 units. Its uncompressed ACT bulk grows from 7,432 to 7,436 bytes.
The subassembly save changes 9 to 10 units. Its bulk grows from 4,945 to 4,947 bytes.
Both typed cursors reach the new physical end. The previous arithmetic predicts residuals of −4 and −2 bytes.

## Workaround

Compare the physical length with the larger of the preceding length and the independently predicted typed end.
Apply the [structural conditions](../../../../../Tasks/Research/CompareFusionAct.md) first.
Both assembly graphs still refuse an unknown class. The length comparison cannot establish the owner or the vendor's allocation policy.
Keep strict refusal and preserve the original evidence.
