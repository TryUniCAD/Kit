# SOLIDWORKS discovery continuation

Native owner returned to the root agent. The authorized desktop-session readback at 2026-12-04T16:49:23.809503+00:00 found the shared oracle mutex free, no SOLIDWORKS processes, and no active or queued controller jobs. Availability is point-in-time evidence. A subsequent launch still needs the ordinary resource checks.

The immutable capture and decoder source was `c002199a9bd492c77eb3392940468f92bf7cc7a4`. The existing resume ran from 16:15:56 to 16:47:48 UTC. Its final exit was 1 with no supervisor failure: two old exhausted capture jobs and three case-level refusals remain explicit. No work was marked Done, no PR was opened, and no qualification or holdout run was launched by this worker.

The three runnable discovery batches physically saved 31 cases. The canonical verifier admitted 28 cases and withheld three up-to cases. Independent verification rechecked every byte in the 28 accepted CAD-only bundles: 268 archives, healthy before/after controls, and distinct clean phase process exits. All 268 archives repeat-decode deterministically; all remain unresolved. Zero features are fully decoded or qualified.

## Evidence

- `TerminalState.json` records the terminal desktop observation and all 55 sample states
- `Batch1Verification.json`, `Batch2Verification.json`, and `Batch3Verification.json` retain independent archive/control/process verification
- `Batch1DecodeSummary.json`, `Batch2DecodeSummary.json`, and `Batch3DecodeSummary.json` bind all 28 immutable decoder results
- `HistoricalRefusalIndex.json` binds all six old mutex refusals; `HistoricalFailures.json` maps the two exhausted jobs to their 24 cases
- `SupportedRpcRetry.json` records the one real startup RPC failure and supported successful fresh-process retry
- `UpToProfileRefusal.json` records the measured circle geometry and conflicting region count
- `ObserverMemoryRecovery.json` records this observer's temporary memory-pressure failure and exact-owned cleanup
- `NativeAttemptInventory.json` confirms 289 saved native archives and 31 measurement receipts across all preserved attempts
- `EvidenceIndex.json` hashes the sanitized receipts

Complete native reports, 28 CAD-only bundles, 28 decoder result objects, and independent verification scripts remain private under `/private/tmp/KitSwResume20261204`. Bundle members were restricted to plain `.SLDPRT` filenames; no vendor software was exported.

## Source repairs and documentation owned by root

The mutex refusal in `RunSolidWorks.ps1:80` becomes a generic fault through `RunSolidPhase.py` and consumes the capture retry budget. All six old attempts refused before any save. Preserve those exhausted jobs. Repair busy-oracle outcome classification and establish a supported source-bound recovery intake rather than resetting their budgets.

Every runnable up-to discovery case was withheld by `CheckProfile.py:115`: a face-supported, fully defined circle reported two regions while its circle geometry and section area matched the requested radius. Do not weaken the assertion to accept arbitrary region counts. Establish the expected or selected region geometry and requalify every remaining gate. The [GetSketchRegions API documentation](https://help.solidworks.com/2025/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ISketch~GetSketchRegions.html) promises an array; it does not establish a one-region invariant for this face-supported case. The mechanism behind the second region remains an inference.

Two broad PowerShell inventory commands outlived their SSH timeouts and grew to about 10 GiB each. Exact command hashes and creation identities matched this observer's commands. Only those two diagnostic shells were stopped; absence was verified, memory recovered, and the unchanged scheduler resumed native plus four offline workers. The internal growth mechanism was not established. Subsequent inventories use bounded Python JSON primitives.

These observations require appropriate root-owned gotcha entries before the parent delivery finishes. Root also owns the live project/register synchronization and all source changes. The worker changed only new sanitized research receipts in this directory.

The next semantic work is direction/frame/operation evidence, native-only record projection, retained native bytes, and uninterpreted native codes. Keep discovery gaps, same-family heldouts, writing, and native conversion acceptance open.
