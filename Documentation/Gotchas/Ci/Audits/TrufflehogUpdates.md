# TruffleHog can replace a verified installation

The queue downloads TruffleHog 3.97.0 and verifies the archive checksum.
The [hosted job](https://github.com/TryUniCAD/Kit/actions/runs/47719487056/job/146303621551) reported version 3.100.1 during the scan.
The checksum covered the download. The CLI could still update itself at startup.

Pass `--no-update` to every scanner process.
Change the pinned version and checksum together when upgrading the scanner.
See the [option definition](https://github.com/trufflesecurity/trufflehog/blob/v3.97.0/main.go) and [queue workflow](../../../../.github/workflows/MergeQueue.yml).
