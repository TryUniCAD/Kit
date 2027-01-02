# Catalogue resubmission needs a fresh receipt directory

Submitting the same plan to the same ledger can reuse its jobs and preserve their
attempt history. Reusing the output directory raises `FileExistsError` when the
batch reaches an existing per-scope submission receipt. The receipt writer opens
each file exclusively to preserve earlier evidence.

Use a fresh output directory for each submission. Keep the same ledger and
plan when checking deduplication. Verify that the earlier receipts and the ledger
job states remain unchanged.
