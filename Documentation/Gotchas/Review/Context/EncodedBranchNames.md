# Encoded punctuation can belong to a Git branch name

Git permits `#` and `%` in branch names. URL encoding produces `%23` and `%25`, which must retain their path-segment meaning. Rejecting every decoded percent or hash character refuses valid live-base lookups before GitHub receives them.

The integrated caller uses the canonical CheckRoute validator, accepts those encoded names and still refuses traversal and encoded separators. The process route inventory records both accepted names and verifies hostile routes never invoke the external executable. See [the repair](../../../Changes/Review/Runtime/ReviewScriptCodeqlAggregation.md).
