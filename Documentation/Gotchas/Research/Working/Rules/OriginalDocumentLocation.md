# Working document hashes include source locations

Two private P03 intake batches retained identical source bytes but recorded
different source paths. Their neutral document digests differed even though
the feature timelines matched. Keep the document hashes for custody and
compare the [feature timeline separately](../../../../Changes/Research/Working/Rules/ReviewedFieldComparison.md)
when checking the effect of a reviewed rule. Never strip location fields
from the actual documents to make their hashes agree.
