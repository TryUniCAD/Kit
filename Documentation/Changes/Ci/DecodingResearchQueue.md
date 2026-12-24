# Decoding research candidate checks

This entry records the research checks introduced by [PR 467](https://github.com/TryUniCAD/Kit/pull/467).
[Data-only changes](DecodingDataCi.md) now follow a shorter path. Research code still requires full candidate validation.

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

## Planning history

The following fields preserve the original `DecodingResearchCi` acceptance requirements and evidence
from [the register before the data-only change](https://github.com/TryUniCAD/Kit/blob/68cc0de3f78c6dcf7f41d9c6424aae24eab9310a/Documentation/Planning/Links.json).
They describe the earlier delivery and its outstanding checks at the time.

```json
{
  "Id": "DecodingResearchCi",
  "Exit": "Trusted complete candidate classification adds artifact and diff plus history secret checks for research; all product platform security and SBOM gates remain required apart from the explicit conditional PR CodeQL policy; real process coverage and current-head CI and configured review",
  "Blocker": "Lightweight product/deep-scan skips superseded; full candidate gates restored, with only administrator-authorized CodeQL exemption retained. Current-head CI and configured review pending; native project sync lacks read:project; queue acceptance remains deferred",
  "Verification": "At 09871c003cd6f628e6aa73815d4408c4866d8599 the remote CI policy job passed 633 of 634 cases and reviewer compatibility passed 74 of 75; repair retains all assertions and snapshot limits",
  "ConflictRepair": "T3 Code Codex /root gpt-6.1-sol medium fix/pr467-conflicts-20261205 integrates main 67b81dd9fd19eef4486f3d67e381efb38a5b3d75 into head 53ef47faaf03f8743b466e21c4cb6ac77117a109; dated source snapshots reconciled without claiming current acceptance; native project sync unavailable without read:project"
}
```
