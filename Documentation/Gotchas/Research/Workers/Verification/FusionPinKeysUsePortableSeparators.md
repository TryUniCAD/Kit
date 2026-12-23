# Fusion source-pin keys need portable separators

A helper's SHA-256 can match while a native preflight still rejects its accepted source pin. In the first ACT contrast attempt, the PC file hashes matched, but `str(path.relative_to(root))` produced backslash keys on Windows. The accepted pin map used slash keys, so dictionary lookup failed before controls, documents or exports.

Use `.relative_to(root).as_posix()` when building portable source-pin keys. Apply the same representation to both map insertion and lookup, including imported-module receipts. Preserve every hash and file ownership check; separator normalization is not a reason to admit unmatched sources.

The [separate ACT Windows stage](../../../../../re/CadCampaign20261204/FusionActTail/WindowsRepair/README.md) preserves the historical script and sealed evidence. Its corrected copy changes only the two key sites. The original 39-archive audit still reproduces byte-identically. Native retry results remain unverified by this child.
