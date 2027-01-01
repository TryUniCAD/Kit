# A stored merge does not prove that two stocks are one body

## Expectation

The second stock of a cut part stores `MergeResult = 1`. The reader reports it as `join`, so the part has one body.

## Actual behavior

The two stocks do not touch. SOLIDWORKS keeps two bodies, as the native measurement in [TwoStockColdNative01.json](../../../../../../re/solidworks/measurements/2026/TwoStockColdNative01.json) shows.
Before this correction, the reader returned one body, `sldprt:body:1`, and no body selection for the cut.

The file has better evidence than the merge setting. Each stock owns one `moAtom_c` object with a body number. The cut names the number and the producer of the body that it changes.

## Workaround

[ReadStockScope](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/StockBodies/ReadStockScope.py) reads these numbers. [ProjectStocks](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/StockBodies/ProjectStocks.py) then checks that the stocks have a gap and that the cut leaves one connected solid.
Use the body identifier, not the feature operation, to find a body. The `MergeResult` parameter keeps its stored value.

If one check fails, the reader keeps the single fallback body. That fallback does not prove that the part has one body.
