# A displaced reader attempt can outlive its ranking

Job identity excludes unrelated changes to a batch. When a selection changes
during a reader investigation, settlement refuses the stale result but the
next batch can select the same job. Repeating only completed jobs then leaves
the investigation waiting for evidence indefinitely.

Use the [bounded retry](../../../../Changes/Research/Working/Rules/DisplacedReaderRetry.md)
for this specific invalidation. Do not retry every evidence hold.
