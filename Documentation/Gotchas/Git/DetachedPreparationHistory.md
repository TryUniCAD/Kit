# A sparse preparation checkout can lack the previous revision’s parent

Moving an offline Windows copy from `3c8349c903987a9661df5bd717ccc87553ce9725` to `42aca68ed6ec5a1f794f07102df18c8a65b34962` failed during the revision walk. The incoming pack supplied the new tree and its selected files, but Git also tried to visit the previous detached commit’s missing parent `857ec8c1b10f135395acdbad24d1e64408b496ce`.

Use an isolated shallow checkout that records every detached tip whose parents were omitted, including the outgoing tip. Keep lazy fetch disabled. In the disposable copy, disabling rename detection for checkout also avoided unrelated blobs outside the sparse set. Verify a clean index, the exact new revision, runner digest and request digest before preparing any cases. Preserve earlier evidence in its original checkout.

[Both packet manifests](../../Changes/Research/Automation/SolidworksPartSessionEvidence.md#preparation-after-976) reproduced after correcting the copied checkout.
