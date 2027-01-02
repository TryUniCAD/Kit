# Measure Fusion ACT record and storage extents

The [offline comparison](../../../../re/Fusion/ActExtent/Compare.py) separates each typed ACT payload from its indexed span.
It checks revision maps, identifiers and component names against the original uncompressed member.
It reports the remaining storage by length and digest. It never publishes the residual bytes.

Use the [replay guide](../../../Tasks/Research/CompareFusionAct.md) with Python 3.14 and a complete Git history.
Supply an unused output directory. Use `--expect` to reject a report that differs from the recorded evidence.

## What the controls distinguish

A change to the final revision map does not predict extra bytes.
In 14 comparisons the final appearance and geometry revisions changed without a residual.
Two saved assemblies grew beyond their preceding bulk length.
One draft resave kept two residual bytes at the same name width, but their values changed.

The [report](../../../../re/Fusion/ActExtent/Evidence/Report.json) accounts for 154,932 typed bytes and 12 residual bytes across 445 records.
All six [reserved predictions](../../../../re/Fusion/ActExtent/Predictions.json) matched.
Three comparisons failed the structural conditions. Ten archives still lack a verified final record owner.
See [growth beyond prior storage](../../../Gotchas/Conversion/Fusion/Records/Storage/ActGrowthExceedsPriorBulk.md) and [type code changes](../../../Gotchas/Conversion/Fusion/Records/Storage/ActTypeCodesMoveBetweenSaves.md).

## Verification and limits

At `49eba9f13ae63234da9f811e6c272968afd9e4fa`, two fresh comparisons produced identical reports, traces and [receipts](../../../../re/Fusion/ActExtent/Evidence/Receipt.json).
The [process tests](../../../../tests/Research/Archives/FusionActExtent/ExtentTests.py) checked replay, output reuse, false typed boundaries and strict Scale rejection.
The [verification record](../../../../re/Fusion/ActExtent/Evidence/Verification.json) retains 16 strict decodes and 21 rejections across the same 37 inputs.
Both CLI runs exited 3. Every decoded document retains an unresolved inventory and native acceptance requirement.

[B08-FusionActExtent](../../../../re/Fusion/ActExtent/Register.json) covers these offline measurements only.
The residual owner, allowed values and vendor finalization behavior remain unknown.
The production reader, writer coverage, feature qualification and native acceptance criteria are unchanged.
