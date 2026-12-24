# Build the reviewer catalog offline

The [runtime installer](../../../../.github/scripts/Review/Runtime/InstallCatalog.cjs)
uses `codex debug models --bundled` from the pinned client with networking disabled.
It requires one configured model, sets its tool mode to `direct` and verifies the SHA-256
of the exact catalog it writes. A missing, duplicated or changed entry stops the build.

When updating the client, verify the extracted entry and its digest on Linux.
Keep every Dockerfile input in the [image receipt](../../../../.github/scripts/Review/Runtime/ImageHashes.py)
and the [publication workflow](../../../../.github/workflows/ReviewImage.yml).
The default branch now republishes on changes to any of those inputs.
Pulling a published image or installing the pinned client for a fresh build still requires network access.

The [PR 765 incident](../../../Gotchas/Review/Runtime/Diagnostics/RuntimeCatalogUnavailable.md)
occurred before the model started. An image failure now produces an unscored report
that names the failed stage and states that no assessment took place.
The [review guide](../../../Tasks/AccountReviewer.md) describes recovery.

With client 0.171.0 and fake credentials, the [isolated client check](../../../../tests/Policy/ReviewBundle/ScopedClient.cjs)
made one connection per case. A rejected TLS handshake and an HTTP 503 both stopped without retrying.
The successful response produced the expected structured report. The [source reader check](../../../../tests/Policy/ReviewBundle/RunBundle.cjs)
also passed with the installed catalog and a loopback service.
In isolated publication and selection processes with simulated Docker and GitHub responses,
the reviewer reused a matching digest, rejected a change to each of the six inputs and
built from trusted sources after a failed image pull. The installer rejected missing,
duplicate and altered entries before writing any output.
Hosted publication and live use of the new image require rollout on the default branch.
