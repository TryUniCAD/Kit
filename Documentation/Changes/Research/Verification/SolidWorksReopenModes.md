# SOLIDWORKS reopen mode comparison

The paired experiment is incomplete. No fresh-process versus same-process equivalence result is available.
The operator stopped native work for the deployment canary on 2026-12-11.
The [sanitized evidence summary](../../../Reference/Research/Verification/ReopenModeComparison.json) retains the selected cases, receipts, measurements and limitations.

## Scope and method

Task `A08c-ReopenModeComparison` is owned by the delegated Codex research agent.
Project item `PVTI_lADOFJcHKs4BtfoKzhQikUQ` was set to In Progress by the programme coordinator.
Dependencies were capture source `b374870f3ad569d60066ebb29b9b2ab8d777b672`, an idle oracle, adequate memory and canary priority.
The exit requires twelve paired cases, three independent fresh repeats, complete comparisons and publication evidence.
These requirements remain open.

Twelve configurations passed the existing `VerifySolid` check against their earlier capture receipts before selection.
Mode A used existing `fresh_process` desktop capture with one worker and group size one.
Mode B used the existing `document_reopen` routine owner for the identical configured input.
Local wrappers added launch gates, memory observation and identity-bound stall monitoring, without new CAD API calls.
The operator increased the stall allowance from 120 to 1200 seconds before native capture began.

## Per-part result

Times include preparation, startup, native work, verification and owned cleanup.
The canceled time is incomplete and cannot establish a speed ratio.
An unscheduled repeat is marked with a dash.

| Part | Recipe                | A: fresh process                 | B: same process                                   | A repeat |
| ---- | --------------------- | -------------------------------- | ------------------------------------------------- | -------- |
| 1    | P03                   | Verified; 1413.937 s; 2 launches | Canceled for canary priority; 450.625 s; 1 launch | Not run  |
| 2    | P01                   | Not run                          | Not run                                           | —        |
| 3    | P04                   | Not run                          | Not run                                           | —        |
| 4    | P02                   | Not run                          | Not run                                           | Not run  |
| 5    | revolve-midplane      | Not run                          | Not run                                           | Not run  |
| 6    | revolve-two-direction | Not run                          | Not run                                           | —        |
| 7    | move-body             | Not run                          | Not run                                           | —        |
| 8    | extrude-midplane      | Not run                          | Not run                                           | —        |
| 9    | extrude-two-direction | Not run                          | Not run                                           | —        |
| 10   | extrude-offset-start  | Not run                          | Not run                                           | —        |
| 11   | extrude-up-to         | Not run                          | Not run                                           | —        |
| 12   | mirror-body           | Not run                          | Not run                                           | —        |

P03 mode A passed controls, independent edits, rebuilds, variants and reopening of all eight saved archives.
Its baseline contained one solid body, volume `9274.100000000002 mm³`, and center of mass `[23.18525, 10, 5] mm`.
Window unresponsiveness lasted 707.755 seconds during building and 622.399 seconds during fresh reopening.
Both stalls recovered without termination.
Mode B was canceled during its initial build, before its first baseline save, after 425.057 seconds of observed unresponsiveness.
Its cleanup error followed explicit operator cancellation and does not establish a model rejection.
Every comparison process exited before the host was released.
The observed minimum free physical memory was 6.545 GiB, above the 4.5 GiB floor.

## Differences and evidence limits

A supplemental comparison used the earlier passing P03 save and the new fresh-build baseline at identical configured input.
This historical pair is separate from the unexecuted A repeat.
The only native baseline difference was a volume delta of `1.8189894035458565e-12 mm³`, within the existing tolerance.
Twenty decompressed streams differed.
The `docProps/core.xml` differences were creation and modification timestamps.
The other nineteen stream differences remain unclassified binary differences, rather than proven semantic changes or proven metadata-only changes.

Both strict public decodes were deterministic and retained 54 unresolved evidence items.
Their 25 JSON differences were source provenance, file identities, timestamps and retained raw feature records.
The remaining decoded fields agreed.
All eight completed mode-A archives also produced deterministic, unresolved public-reader results.
No mode-B saved archive exists for a paired byte or decoder comparison.

The legacy P01–P04 collector omits surface area, bounding box, mass and inertia.
Program recipes add bounds and detailed operation and parameter readback, but do not expose a complete mass-property vector.
These missing measurements and opaque records prevent a complete semantic-equivalence claim.
A retained setup probe also failed before measurement because the local wrapper passed a `PyHANDLE` directly to `ctypes`.
That probe took 1.360 seconds and started one application, but did not preserve its native identity receipt.
The process inventory was empty after the isolated runner exited.
The corrected measured attempts retained PID and creation-time receipts.

## Conclusion and publication boundary

Same-process reopening is neither proved equivalent nor shown semantically different by this interrupted experiment.
No criteria change is proposed from these partial results.
[Criterion C7](../../../Reference/Operations/CadSuccessCriteria.md) and production acceptance requirements remain unchanged.
The earlier three-case observation also lacks byte comparisons and does not close this experiment.

Only this note and its sanitized JSON summary are published.
Raw CAD, decoded documents, native logs and local wrappers remain on the authorized local host.
No guard state, cohort, ledger or vendor binary is included.
Native product acceptance, portable completeness and conversion qualification are not claimed.
Documentation formatting and source inspection are publication checks, not substitutes for the missing experiment or remote CI.
