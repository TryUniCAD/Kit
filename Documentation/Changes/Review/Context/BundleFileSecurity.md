# Review bundle file security

The bundle collector, reader and coverage validator constrain command-line paths to their configured roots before accessing them. Regular files are opened without following a final symbolic link and checked through the opened descriptor. The cache is verified against its Git object identity before use, and the bundle is written from the verified bytes instead of copying a cache path that could change after verification. The reader still verifies the manifest digest, source length and SHA-256; the coverage ledger remains separate from the read-only source mount.

The existing command-line arguments and coverage requirements are unchanged. The reader relies on its read-only source mount and the collector's private bundle directory to protect parent directories from concurrent replacement. The descriptor check does not make writable parent directories safe against a concurrent attacker.

The host process integration regression passed with 87 changed files, traversal, tampering, missing coverage, oversized content and corrupt-cache recovery. The combined host process regression passed in 7.40 seconds. The rebuilt container and real-client delivery regression passed in 35.21 seconds, including rejection of a final-component source-manifest symlink. The pinned queue CodeQL scan remains required and has not been verified locally.
