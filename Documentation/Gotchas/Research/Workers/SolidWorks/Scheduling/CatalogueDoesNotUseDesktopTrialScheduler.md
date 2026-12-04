# Desktop trial scheduling does not schedule catalogue recipes

## Expectation

Desktop batch editor/reopen settings might appear to optimize every invocation of the programme command.

## Observed behavior

Source/template/depth mode uses the desktop scheduler. Catalogue mode delegates to `RunAuthorBatch`, whose native pool has capacity one and whose batch runs authoring followed by verification serially. PR 466's generated single-part trial rate therefore does not measure the full catalogue path. The full source `0f151e86505684667b610f03a4f25ca50dbb7fd9` campaign qualified 62 cases in 3397.303 seconds; its case denominator differs from the 24-trial desktop benchmark.

## Workaround

Use the explicit fresh-process catalogue desktop host settings in [catalogue desktop batching](../../../../../Changes/Research/Supervisor/Catalogue/CatalogueDesktopBatching.md). Compare the same selected catalogue cases through the complete invocation, with all startup, preparation, retry and shutdown time. Preserve native receipts and unresolved qualification flags. Throughput measurements from another corpus cannot substitute for that comparison.
