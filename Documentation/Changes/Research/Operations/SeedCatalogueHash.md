# Preserve the seed catalogue hash

When recording a seed, BundleOps now retains the worker catalogue digest in the sealed file list.
Each capture entry still identifies its own report in the object store.
No configuration or receipt format changes are needed.
The fix applies to newly generated entries and does not rewrite existing evidence.

The Windows deployment fixture exercised two synthetic cohorts with six cases each.
The guard accepted both original catalogues, rejected each after a one-byte change and accepted the restored files.
The fixture then installed the synthetic runtime successfully.
The check used simulated native evidence and did not launch CAD.

See the [hash mismatch diagnosis](../../../Gotchas/Research/Operations/SeedCatalogueHashShadowed.md).
