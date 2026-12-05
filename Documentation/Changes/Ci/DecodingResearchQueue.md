# Decoding research candidate checks

Eligible research candidates run additional artifact, syntax and secret checks
alongside full queue acceptance. The full product suite, platform compatibility,
type/steering validation, other security scanners and SBOM jobs remain required.
The sole scan exemption is [conditional PR CodeQL](DecodingPrCodeql.md), explicitly
authorized for decoding-only PRs and duplicate queue analysis. Production decoding
uses that separate CodeQL policy and retains full candidate acceptance.

## Research classification

The exact candidate comparison and trusted-base `.github/DecodingResearch.json`
select the additional research checks. Every path and rename source must qualify,
and a primary research path is required. Binary or omitted patches, writer/encoder
paths, mixed or unverified scope and large comparisons do not select the additional
artifact job. They still run the normal complete candidate gate. API errors and
malformed policies fail validation. No label or PR title bypasses a gate.

## Required checks

The artifact job checks diffs, Python 3.14 syntax, JSON/JSONL, symbolic links and
executable files without executing proposed research programs. Checksum-pinned
Gitleaks scans both the net diff and every candidate-range commit with upstream
rules and redacted output. Positive and negative controls run before scans.
Historical audits retrieve controls through the repository API at the immutable
executing workflow revision, independently of shallow source checkouts.

Research classification does not defer other checks or select a smaller CI phase.
Both CI aggregation and the queue shell gate require the full applicable inventory
and the additional research job when selected. Missing, skipped or failed required
jobs block acceptance. CodeQL runs before enrollment for non-decoding PRs; explicit
manual audits retain CodeQL. Repository protections and merge authorization remain.

## Verification

Checksum-verified Gitleaks 8.30.1 passed ordinary-text exit 0 and synthetic-token
exit 23 controls. An added-then-removed synthetic secret was detected in the Git
range despite an empty final diff. Static workflow security, formatting and path
checks passed before publication. Updated real selector, aggregator and shell
process coverage runs through remote CI; local execution was rejected by automatic
approval review as policy unit tests. Current-head CI, configured review and native
queue acceptance remain required. No decoding correctness or native CAD acceptance
is claimed by these infrastructure checks.

## Superseded proposal

The original PR proposed a lightweight research queue with product/deep-scan skips.
That proposal is superseded: only CodeQL has the current explicit exemption.
Historical verification at `09871c003cd6f628e6aa73815d4408c4866d8599` concerned
the former proposal and does not establish current acceptance. Original source
receipts and unfinished research requirements remain unchanged.
