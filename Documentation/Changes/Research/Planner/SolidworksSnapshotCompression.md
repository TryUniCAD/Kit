# Rebuild the SOLIDWORKS catalogue from a compressed snapshot

The saved API inventory now uses gzip. Pass `re/solidworks/PlannerCatalog/Sources/ApiSnapshot.json.gz` to `BuildCatalog.py --api-snapshot` with the feature plan and an unused output directory.
The [catalogue guide](../../../Reference/Research/SolidworksPlannerCatalog.md#collection-and-verification) gives the full command.
Fresh, uncompressed collector JSON still works.

The builder checks the 128 MiB limit on both the stored file and the decompressed bytes.
It fingerprints the decompressed JSON and retains the logical source name `Sources/ApiSnapshot.json`.
The inventory describes API declarations. Each feature still needs independent evidence before qualification.

At [`49733a4f69`](https://github.com/TryUniCAD/Kit/commit/49733a4f697c0973b2bf5abef95557343f1b6c53), all eight [catalogue process checks](../../../../tests/SolidworksCatalog) passed on macOS with Python 3.14.6.
The compressed and plain inputs reproduced the saved catalogue. The builder rejected truncated and oversized gzip inputs without publishing a destination.
Decompression reproduced all 38,443,799 original bytes with SHA-256 `41dce9b373864e2d432257f4907dea72c74465951852fbe2241041110b6d0f22`.
