# Conversion completion backlog

`A08c-SolidWorksFailureDiagnostics` is checking in [PR #478](https://github.com/TryUniCAD/Kit/pull/478).
The [automation register](../Reference/Research/AutomationSteps.md#status-and-ownership) owns its configured capture diagnostic scope and remaining native evidence.
The production conversion boundary is unchanged.

`A08c-SolidWorksOpenRetry` is checking in the [automation register](../Reference/Research/AutomationSteps.md#status-and-ownership).
It adds bounded native startup recovery and stage measurements to the continuous capture dependency in PR #288.

## Purpose and authority

`A08c-ContinuousSolidWorks` is checking under the [automation register](../Reference/Research/AutomationSteps.md#status-and-ownership).
Codex owns persistent research capture and document reopening on `codex/solidworks-capture-batching`.
Delivery is [PR #288](https://github.com/TryUniCAD/Kit/pull/288).
The bounded P01/P03/P04 comparison, controller overlap and resume evidence are recorded in the change entry.
The merged delivery has recorded capture evidence. Configured review, forced part-open recovery evidence and broader native qualification remain pending.
The production conversion boundary and fresh-process acceptance requirements are unchanged.

Use this register to find work on the path from the current SDK to the [completion roadmap](../../Roadmap.md).
Each task records its delivery boundary, owner, dependency and observable completion condition.
This register does not authorize a merge or assign new work to a person.
The [SOLIDWORKS reader and writer plan](SolidworksReaderWriterPlan.md) gives the feature order and native checks for same-format round trips.
The [encoder child steps](../Reference/Research/AutomationSteps.md#deterministic-encoder-work) track the first deterministic SOLIDWORKS and Fusion round trips.

The baseline is main `e04e7b78699d3f567409937007b00b567620078a`, inspected on 2026-11-15.
The open PR inventory below was read from GitHub on that date.
PR head links pin the observations. They do not establish current review or CI readiness.
Refresh the inventory before claiming work.

[PR #94's step register](https://github.com/Stephen316/Kit/blob/25d9104cebfa2106e0f950cc01c49b9b61d0c879/Documentation/Reference/Research/AutomationSteps.md)
owns its A01–A16 status and individual claims.
Its [plan](https://github.com/Stephen316/Kit/blob/25d9104cebfa2106e0f950cc01c49b9b61d0c879/Documentation/Reference/Research/AutomationPlan.md)
keeps programme implementation on that PR, including later feature and format expansion.
The broad plan does not mean that every later gap is actively being implemented.
Record a child claim there before starting overlapping work.
Existing separate PRs retain their own delivery boundaries.

## Status and ownership rules

Task `A08-ReaderClaimRecovery` is a bounded active research infrastructure repair owned by the Codex implementation worker on `t3/reader-claim-recovery`, delivered in [PR #575](https://github.com/TryUniCAD/Kit/pull/575). The [owning register](../Reference/Research/AutomationSteps.md#status-and-ownership) records dependencies, project synchronization and exit conditions. Local process gates passed at implementation `d402efa03d24f8f2fb7fa426dbdb6fff30febfb7`; current-head configured review remains pending. It repairs queued claim isolation only; no conversion milestone or native acceptance boundary changes.

| Status    | Meaning                                                                                      |
| --------- | -------------------------------------------------------------------------------------------- |
| Available | No matching implementation PR was identified. Prerequisites permit a scoped task claim.      |
| Active    | An identified PR or owning register records current implementation.                          |
| Blocked   | An identified prerequisite or missing evidence prevents the next dependent acceptance step.  |
| Planned   | In scope for a later milestone. Implementation ownership or prerequisites remain unresolved. |
| Complete  | The exit condition has revision-bound evidence. A PR link alone is insufficient.             |

`Unassigned` means no task owner is established by the inspected evidence.
A PR author is a contact for that PR, not an inferred owner of all future work.
For programme tasks, the linked step register supplies individual ownership.
Availability is a dated observation, not a permanent reservation.

## Work register

| ID  | Deliverable                                            | Status    | Owner and delivery                                    | Depends on                                   | Exit condition                                                                                                                                        |
| --- | ------------------------------------------------------ | --------- | ----------------------------------------------------- | -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| B01 | Supported version, feature and route matrix            | Active    | Codex B01 matrix worker; scoped delivery below        | Current source and PR inventory              | Every intended family has explicit file types, vendor versions, feature scope and directional routes, with evidence or named gaps.                    |
| B02 | Independent paired semantic qualification              | Blocked   | PR #94 register: A02d, A04c, A05c                     | Licensed native readback and source evidence | Initial paired sketches, bosses and cuts have independent inventories, resolved bindings and measured controls.                                       |
| B03 | Graph comparison and proven format rules               | Blocked   | PR #94 register: A06, A07, A09                        | B02                                          | Ambiguities, field rules and counterexamples are traceable. Qualified comparisons and held-out codecs pass remote gates.                              |
| B04 | Portable neutral-to-native writers                     | Blocked   | PR #94 register: A11, A12; coordinate PR #121         | B03 and independently understood grammar     | Both writers derive every byte and required relationship from portable semantics, without donor blocks or a CAD runtime.                              |
| B05 | First bidirectional editable conversion                | Planned   | PR #94 register: A13                                  | B02–B04 and application workers              | Both initial directions pass public SDK, preservation, independent edits, restore, rebuild, save and fresh-process reopen.                            |
| B06 | Ordinary part histories and schema coverage            | Planned   | PR #94 register: A16; child owners unassigned         | B05 and feature-specific evidence            | Qualified sketches, constraints, expressions, cuts, revolutions, finishing operations, patterns and geometry pass held-out route acceptance.          |
| B07 | Complete assembly, configuration and drawing semantics | Planned   | PR #94 register: A16; coordinate drawing PRs          | B06 and independent native controls          | Supported documents preserve all occurrences, mates, variants, dependencies, drawing dimensions and links through edit/rebuild and reopen.            |
| B08 | Integrate existing native-format and evidence work     | Active    | Each existing PR below owns its scoped delivery       | Each PR's implementation and gates           | Accepted implementations are integrated without reviving donor writers. Their exact capability limits enter B01 and B12.                              |
| B09 | Remaining CAD family adapters                          | Planned   | PR #94 register: A16 child claims                     | B01, B05 and family-specific grammar         | All nine roadmap families have qualified native reads and independent writes for their declared version scope.                                        |
| B10 | CLI workflow and error usability                       | Available | Unassigned; separate scoped PR                        | Existing CLI and documented supported cases  | Representative users install, select formats, convert, inspect results and recover from refusal without undocumented assistance.                      |
| B11 | Documentation accuracy, accessibility and evaluation   | Available | Unassigned; separate scoped PR                        | Current public contracts                     | Task guides match source and support limits. Rendered/narrow-view and representative-user findings are resolved or recorded explicitly.               |
| B12 | Directional conversion acceptance matrix               | Planned   | Unassigned release owner; reuse PR #94's A13 evidence | B01 and each supported route                 | Every promised direction/version passes all CAD criteria on independent cases. Unsupported combinations refuse before output mutation.                |
| B13 | Unattended research and operating evidence             | Planned   | PR #94 register: A15                                  | A07, A08b and A14; A10 only when enabled     | The two-week pilot records recovery, parked jobs, interventions and independently accepted documents unlocked.                                        |
| B14 | Release, runtime and security qualification            | Planned   | Unassigned release owner; separate scoped PRs         | Qualified release subset, B10–B12            | Clean supported installations, runtime isolation, bounded inputs, destination safety, required security gates and reproducible release evidence pass. |

M6 requires all promised routes, not merely the first narrow release subset.
B14 can qualify earlier subsets while B06–B09 continue.
B03's parent is not complete merely because its deterministic scheduler has process evidence.
B04's parent is not complete merely because controlled constructor probes exist.
The [P03 constraint intent scope](../Reference/Research/AutomationSteps.md#a12-solidworks-writer-research) covers source-bound logical input for one constrained rectangle in [PR #314](https://github.com/TryUniCAD/Kit/pull/314). [PR #325](https://github.com/TryUniCAD/Kit/pull/325) generates the bounded candidate from a persisted request. Its [independent SDK readback](../Changes/Research/Encoder/ConstrainedBoss/ConstrainedBossSdkReadback.md) records the default geometry refusal and the design-only relation-order difference. The [Fusion cuboid generator](https://github.com/TryUniCAD/Kit/pull/307) and [native SOLIDWORKS plane witness](https://github.com/TryUniCAD/Kit/pull/310) cover separate bounded research milestones. The [installed P03 admission matrix](../Changes/Research/Readers/Comparison/PinnedPublicAdmission.md) records the current native-history and material refusals. Full source and public writer qualification remain open. [PR #335](https://github.com/TryUniCAD/Kit/pull/335)

`A13-P03FusionBossRequest` verifies a source-free replay through the existing Fusion research Boss writer. The shared encoder worker owns request custody. The agreed scope includes the existing Fusion research probe files. The scope keeps the source Origin, ordered sketch relations and Boss operation distinct from the generated target roles. Two fresh processes reproduce the archive, and public strict readback returns a read-only document. Full history and vendor acceptance remain open. [PR #339](https://github.com/TryUniCAD/Kit/pull/339) · [Replay evidence](../Changes/Research/Readers/Comparison/FusionBossRequestReplay.md) · [Owning register](../Reference/Research/AutomationSteps.md#step-register)

`B04-SW2026-PARTITION-VERTEX-BOUNDARIES` is active in the SOLIDWORKS reader lane on `codex/sw-active-partition-vertex-read`. The [separate delivery PR #340](https://github.com/TryUniCAD/Kit/pull/340) is open. It depends on the [PR #121 reader](https://github.com/TryUniCAD/Kit/pull/121) at `c0a401a607` and the existing B04 partition proof. It must validate whole-owned vertex boundaries through the existing complete graph check and recover only absent active partitions. Existing legacy and terminal-fin behavior remain required. [Child claim](https://github.com/TryUniCAD/Kit/pull/334#issuecomment-7183089655) [B04 partition proof](https://github.com/TryUniCAD/Kit/blob/c0a401a607759fb0c2589647c2a22af65ebb7ce1/re/solidworks/records/SdkPrismPartition2026.md)

`A13-P03FusionNativePlan` adds a sealed preparation path for the exact [generated Fusion Boss](https://github.com/TryUniCAD/Kit/pull/339). The shared owner verifies the request, archive, report, helper code and healthy control for the existing two-phase witness. Preparation produces a plan for later native execution. Non-macOS preparation remains offline only. [PR #342](https://github.com/TryUniCAD/Kit/pull/342) · [Verified offline plan](../Changes/Research/Readers/Comparison/FusionBossNativePlan.md) · [Owning register](../Reference/Research/AutomationSteps.md#step-register)

## B08-ReaderWriterSwarm

Task `A16-ReaderWriterSwarm` is active under the
[automation register](../Reference/Research/AutomationSteps.md#a16-readerwriterswarm-reader-and-writer-implementation).
Codex session `01a2312a-51f2-7e61-8a76-99cd097a511f` coordinates three implementation workers.
The SOLIDWORKS, Fusion and shared-conversion packages retain separate ownership.
Delivery is consolidated into [PR #437](https://github.com/TryUniCAD/Kit/pull/437),
[PR #440](https://github.com/TryUniCAD/Kit/pull/440) and [PR #441](https://github.com/TryUniCAD/Kit/pull/441).
Superseded PRs #438 and #439 are closed after verified content preservation.
Their dependencies and observable exits remain in that register.

Existing PRs retain their scoped implementations.
The collision snapshot records refreshed forge states and exact head/base revisions.
A branch implementation is distinct from integrated production support.
Each new delivery retains missing source semantics, native evidence and held-out requirements explicitly.
B02–B07 remain unfinished until their own acceptance conditions pass.
The [compatibility refresh](../Changes/Planning/ReaderWriterCompatibilityRefresh.md) records 152 passing checks on exact newer source revisions and preserves the earlier 137-check record.
Selected native edit evidence and research constructors retain their own narrower qualification limits.
The [expanded verification checkpoint](../Changes/Planning/ReaderWriterVerificationExpansion.md) retains the original checkout failures, independent source-value defect and repaired preparation checks.
Public candidate preparation remains separate from qualified native publication; exact material ownership, general color behavior and broader source semantics remain active work.
The [intake verification checkpoint](../Changes/Planning/ReaderWriterIntakeVerification.md) records 205 selected cases verified across the initial run and a fixture-complete retry.
It preserves both original reports and does not qualify later source revisions or native publication.
The [publication admission checkpoint](../Changes/Planning/ReaderWriterPublicationVerification.md) records 38 selected SDK/CLI cases across retained attempts.
The checked route still has no qualified native receipt.
The SOLIDWORKS reader owns binary analysis separately from the shared native application's sole owner.
The [measured progress checkpoint](../Changes/Planning/ReaderWriterMeasuredProgress.md) adds a passing 27-case SDK/CLI composition and independently checked native reports.
It retains the unfinished input-handle alias repair, annular circle/profile/radial projection and saved-body ownership.
Separate material-role diagnostics do not qualify the new blue/green production candidates.
The [linked-reader checkpoint](../Changes/Planning/ReaderWriterLinkedReaderVerification.md) records the verified handle-alias repair, sixteen annular reads and the twelve-case targeted follow-up after two retained first-body assertion failures.
Blue now has an eight-lifetime two-driver native bracket with independent root replay; legacy appearance, texture mapping and two linked material identity differences still block publication.
Independent green native and mapping-rule held-out evidence, selected annular regions and saved-body partition ownership remain open.
See the [delivery record](../Changes/Planning/ReaderWriterSwarmDelivery.md).

## B14-RecordDecodeCache: JSON reconstruction performance

Codex owns the scoped type-information cache on `codex/cache-record-types`, based on main `625bdbf9efa35d0fdc4939c59f68561aa927db4b`.
Delivery is [PR #286](https://github.com/TryUniCAD/Kit/pull/286).
Dependencies are the existing interchange codec and public document APIs.
The exit requires identical canonical JSON, preserved validation and compatibility behavior, current-head CI, and configured review.
The [change entry](../Changes/Research/Readers/Performance/RecordLayoutCache.md) records the paired measurements and verification.
This task does not change the supported format boundary or close B14 release qualification.

## Important gap boundaries

### B08-CapsuleDepth

Status is checking. [Task 365667014](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365667014) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-capsule-edits-01a2d14d`. [PR #1015](https://github.com/TryUniCAD/Kit/pull/1015) opened at `93d1a0866e2b132d0e0e48a47cd75118ae5083b2` ([delivery 365673359](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365673359)). [Capsule depth edits](../Changes/Commands/Parts/SolidworksCapsuleDepth.md#evidence) at `324ac083a066f558ab3b2827245950e53b4542a9` restored all 64 projected designs and 32 original solids on the Windows SDK. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1014](https://github.com/TryUniCAD/Kit/pull/1014) at `9ebee052ce88bf2fb2feef204984085842bd60ec`.
Change D1 in millimetres, verify the regenerated original and the edited design, preview the analytic solid, restore the original JSON and refuse stale projections. Require shared candidate checks and review. No native writing.
Use only the [generated capsules](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedCapsuleSolids.md). No exclusive CAD resource requested. Original save semantics, reserved inputs, driving sketch constraints and native qualification remain separate.

### B08-CapsuleRead

Status is checking. [Task 365651801](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365651801) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-capsule-read-01a2d14d`. [PR #1014](https://github.com/TryUniCAD/Kit/pull/1014) opened at `8a9ccb93837dac68126311e4d831f842066e998d` ([delivery 365663837](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365663837)). [Capsule solids](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedCapsuleSolids.md#evidence) at `2b6d14c7b8f509e2a4112332b1d8f62bdf431970` recovered and measured 32 generated solids on the Windows SDK. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1013](https://github.com/TryUniCAD/Kit/pull/1013) at `6dd3232bdff32ad4a0bb73586ba2c663553db36a`.
Prove all ordered streams from typed input, read generated capsules in design and geometry modes, calculate six-face solids and compare analytic measures. Require strict refusals and shared candidate checks. No generic mixed loop or native acceptance.
Use the [shared capsule rules](../Changes/Solidworks/Construction/SharedCapsuleBosses.md) and their disclosed inputs. No reserved data or native resource. Existing author assignments, native lifecycle and production publication remain separate.

### B08-CapsuleBoss

Status is checking. [Task 365633451](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365633451) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-capsule-boss-01a2d14d`. [PR #1013](https://github.com/TryUniCAD/Kit/pull/1013) opened at `78ddbafcb052308c0cdd5770a40be522042dfbc3` ([delivery 365648835](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365648835)). [Capsule preparation](../Changes/Solidworks/Construction/SharedCapsuleBosses.md#evidence) at `c1fee3d8c4f1476529274a60eab950c6dab86229` retained the six points and D1 in all 32 Windows SDK archives. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1011](https://github.com/TryUniCAD/Kit/pull/1011) at `8171d33bd53c86af3f4230e17189f61db1f44837`.
Build a closed two-line and two-arc sketch with shared endpoints and a blind depth from neutral design, refuse inconsistent graphs, verify against disclosed evidence and pass shared checks. No generic slot or native acceptance.
Use only the [disclosed capsule rules](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/CapsuleExtrusionSynthesis2026.md) and shared writer. No held-out payloads or CAD resource. Existing owner assignments, native lifecycle and production publication remain separate.

### B08-OffsetPreview

Status is checking. [Task 365607668](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365607668) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-offset-preview-01a2d14d`. [PR #1011](https://github.com/TryUniCAD/Kit/pull/1011) opened at `a17bf246fdf4c3241bb3521db470fa69982092a6` ([delivery 365621217](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365621217)). [Offset edits](../Changes/Commands/Parts/SolidworksOffsetEdits.md#evidence) at `993d3b03a7973555aef5d553f10056741f40400e` restored the original JSON for 36 edited solids on the Windows SDK. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1010](https://github.com/TryUniCAD/Kit/pull/1010) at `ad2fa41ec41c4b3b389f3f7941600e967c386395`.
Change the plane distance, circle radius, extrusion depth or side, verify the baseline and preview a fresh solid. Require reversible design edits, stale input refusals, shared integration cases, candidate execution and review. No native writing.
Use the generated candidates from [#1009](https://github.com/TryUniCAD/Kit/pull/1009). No exclusive CAD resource requested. Original-save semantics, reserved requests and native qualification remain separate.

### B08-OffsetSolids

Status is checking. [Task 365594948](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365594948) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-offset-solids-01a2d14d`. [PR #1010](https://github.com/TryUniCAD/Kit/pull/1010) opened at `07653467215d7446a6ff3d38b7d7f5df5cc63a31` ([delivery 365604348](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365604348)). [Offset solids](../Changes/Solidworks/Inspection/Parts/Curves/PrincipalOffsetSolids.md#evidence) at `586ebf7e29e848e0d35d04104d0b534165a9e59e` recovered all 18 generated solids in the Windows SDK. Each editable projection reconstructed the exact digest. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1009](https://github.com/TryUniCAD/Kit/pull/1009) at `1b57df01c1fcf242bee1a1de848423af829e5e86`.
Open generated offset parts in strict SDK geometry and design modes. Recover the signed support, driver and profile, prove every stream and verify cylinder volume, area and centroid. Require refusals on changed data, shared candidate execution and review.
Use the disclosed designs from [#121](https://github.com/TryUniCAD/Kit/pull/121) at `2a5df64b86454ac01518b71bb97e57ca0205ef96`. No exclusive CAD resource requested. Original-save semantics, the two reserved requests and native qualification stay outside this scope.

### B08-SharedOffset

Status is checking. [Task 365576092](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365576092) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-shared-offset-01a2d14d`. [PR #1009](https://github.com/TryUniCAD/Kit/pull/1009) opened at `6d183e86ded8099337886c186bc7c646f0f49b2a` ([delivery 365591531](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365591531)). [Shared offset planes](../Changes/Solidworks/Construction/SharedOffsetPlanes.md#evidence) at `2144cc22496eca2bce3ed2c3e3e9298369b01820` reproduced 18 archive digests across two Windows SDK runs. Native validation and shared candidate execution are pending. Work on 2027-01-01 builds on [#1007](https://github.com/TryUniCAD/Kit/pull/1007) at `c72425d7744b63176739a370eaf96c327fbcd88a`.
Build the linked plane, dimension, profile and forward boss from authored input on Front, reversed Top and Right. Verify generated identifiers, support transforms and independent edits through shared integration cases. No original save decoding or publication.
Use the disclosed source rules and designs from [#121](https://github.com/TryUniCAD/Kit/pull/121) at `2a5df64b86454ac01518b71bb97e57ca0205ef96`. Keep both reserved requests closed. No CAD host reserved. Original-save capture and qualification remain with CadCampaign20261204. This change only prepares independent generated inputs.

### B08-RevolvePreview

Status is checking. [Task 365564637](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365564637) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-revolve-preview-01a2d14d`. [PR #1007](https://github.com/TryUniCAD/Kit/pull/1007) opened at `1b77cdd5abec95039a6a2f4de64c095b206ccb22` ([delivery 365571137](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365571137)). [Revolution angle edits](../Changes/Commands/Parts/SolidworksRevolveEdits.md#evidence) at `aeab9475fce19215f2136f982428b2c01f96873e` restored each original projection exactly across eight SDK edits. Both edited volumes agreed with existing observations to within 2.1 × 10⁻¹⁶ relative error. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1006](https://github.com/TryUniCAD/Kit/pull/1006) at `ede6aff149438b6cb51b1a15a3a6a119930f9f0d`.
Rebuild the two disclosed principal revolutions after a driving angle edit from validated Kit JSON. Compare with historical edit observations and reject invalid angles and stale source documents in shared CI. No native publication.
Use the two disclosed historical edits from [#244](https://github.com/TryUniCAD/Kit/pull/244) at `f7e5cf5984ea518df7e50d0af8a24d3e721d9bb0`. Do not open the 60 reserved saves. No CAD host reserved. Leave publication, the independent original-reader campaign and the thin and alternate end modes separate.

### B08-RevolveSolids

Status is checking. [Task 365546332](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365546332) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-revolve-solids-01a2d14d`. [PR #1006](https://github.com/TryUniCAD/Kit/pull/1006) opened at `066f00936a9d0927b64764f67bc45d158f80e29e` ([delivery 365556986](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365556986)). [Principal revolve solids](../Changes/Solidworks/Inspection/Parts/Curves/PrincipalRevolveSolids.md#evidence) at `ddab1289569c4284dde1e4bc470c01f2a0326f94` recovered the actual support, signed axis and six-face body for both encoders. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1004](https://github.com/TryUniCAD/Kit/pull/1004) at `fb4395e3d3ced60a59eec1bba1b27cb7acd019e7`. Integrated its explicit endpoint correction at `dee86089e1a5e3fcc39f7acd42825253126018a4`.
Read the two generated one-sided revolutions from each compression mode, recover the driving angle and selected axis, construct analytic solids only after complete stream regeneration, and reject inconsistent inputs in shared CI. No saved-document or publication claim.
Reuse the exposed field knowledge and measurements from [#244](https://github.com/TryUniCAD/Kit/pull/244) at `f7e5cf5984ea518df7e50d0af8a24d3e721d9bb0`. Do not open the 60 reserved saves. No CAD host reserved. Leave publication, the independent original-reader campaign and [#247](https://github.com/TryUniCAD/Kit/pull/247) and [#248](https://github.com/TryUniCAD/Kit/pull/248) separate.

### B08-SharedRevolve

Status is checking. [Task 365528687](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365528687) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-shared-revolve-01a2d14d`. [PR #1004](https://github.com/TryUniCAD/Kit/pull/1004) opened at `5c720956a11ac2448dc95f60c5cfd54bf7bf4c8d` ([delivery 365542678](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365542678)). [Shared principal revolutions](../Changes/Solidworks/Construction/SharedPrincipalRevolves.md#evidence) at `5c4f3e61c99a3e5c9c7f12500c9afed3eda134f7` matched both classic archive digests and all ten streams with either encoder. Shared candidate execution is pending. Work on 2027-01-01 builds on [#999](https://github.com/TryUniCAD/Kit/pull/999) at `6648f1ddfedf77b290bca1b0716d854add0897bb`.
Construct the two disclosed one-sided revolve designs from neutral inputs using a single field table, verify generated archives against measured digests, reject unsupported shapes, and exercise the shared candidate. No publication or held-out claim.
Use only disclosed construction, requests and receipts from [#244](https://github.com/TryUniCAD/Kit/pull/244) at `f7e5cf5984ea518df7e50d0af8a24d3e721d9bb0`. Keep its publication scope, [#247](https://github.com/TryUniCAD/Kit/pull/247), [#248](https://github.com/TryUniCAD/Kit/pull/248) and the separate original-reader campaign independent. Leave the 60 reserved saves closed.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-PartEditGeometry

Status is checking. [Task 365486653](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365486653) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-part-edit-geometry-01a2d14d`. [PR #999](https://github.com/TryUniCAD/Kit/pull/999) opened at `cf9821aee65eb567b1ec5133921549d4406c475a` ([delivery 365492509](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365492509)). [94 dimension previews](../Changes/Commands/Parts/SolidworksPartEditPreviews.md#evidence) matched the planned volumes within 7e-16 relative on Windows at `f1f20475d3ab4b88a226f92382f18df6609d475e`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#998](https://github.com/TryUniCAD/Kit/pull/998) at `3b775e2336a3a42465dc6ed4d82700fdd3436b22`.
Validate the original projection and return only rebuilt geometry and body summaries for independent edits. Exercise generated designs, stale inputs and unchanged publication gates.
Return geometry and body summaries from typed plans after source regeneration. No native resource, new writer or measurement claim.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-GeneratedShellSolid

Status is checking. [Task 365475496](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365475496) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-shell-solid-01a2d14d`. [PR #998](https://github.com/TryUniCAD/Kit/pull/998) opened at `a969ef149ab15ae527e4a4eff0bbe5a91f86295a` ([delivery 365482054](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365482054)). [Ten shell readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedShellSolid.md#evidence) matched the pending requests on Windows at `e025d1f24a0607a3ed0b8f3ba11f39d7ed27744b`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#997](https://github.com/TryUniCAD/Kit/pull/997) at `1f522880d25e725482a2b423b0ae08b759a4c5fe`.
Compare every generated stream. Keep the two driving dimensions, selected end cap and final body identity. Derive and check the eleven faces, area, volume and centroid. Require JSON replay, archive and measurement refusals, review, CI and merge group execution.
Reuse the single opening rim from [#262](https://github.com/TryUniCAD/Kit/pull/262) with the shared constructor from [#975](https://github.com/TryUniCAD/Kit/pull/975). Keep the original cancelled delivery, source controls, separate [#252](https://github.com/TryUniCAD/Kit/pull/252) writer, [#255](https://github.com/TryUniCAD/Kit/pull/255) saved reader and [#257](https://github.com/TryUniCAD/Kit/pull/257) rollback independent.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-PrismSurface

Status is checking. [Task 365466098](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365466098) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-prism-surface-01a2d14d`. [PR #997](https://github.com/TryUniCAD/Kit/pull/997) opened at `652a8d89e55677bfc169323eb1a57d0e27db0c01` ([delivery 365472490](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365472490)). [Nineteen strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksPrismSurfaceArea.md#evidence) reproduced the measured files on Windows at `da6a4edb5b680829a3bc48d5e61ff0c6a1a00d24`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#996](https://github.com/TryUniCAD/Kit/pull/996) at `33699f664d60c71e5896c782e72d56b5f86c1e6d`.
Carry the analytic area and check the volume and extents against the closed planar shell. Keep design-only and saved-body reads separate. Exercise strict read, JSON, typed publication, review, CI and candidate execution.
Keep the active partition authoritative. Compare the eight original and edited generated straight-sided files and keep [#989](https://github.com/TryUniCAD/Kit/pull/989) compression options. Saved prism and native lifecycle work stay separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-GeneratedCutSolids

Status is checking. [Task 365454490](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365454490) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-stock-solids-01a2d14d`. [PR #996](https://github.com/TryUniCAD/Kit/pull/996) opened at `b462c2963709d55e63e2d8932b4df07fcef9db0b` ([delivery 365463288](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365463288)). [One strict readback](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedCutSolids.md#evidence) reproduced the measured archive on Windows at `036f4ae2438e74bc21fd81e6826fe84d6bee2400`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#995](https://github.com/TryUniCAD/Kit/pull/995) at `c9c853d621c271e547a77e107974c59316eec548`.
Match every ordered stream from the shared constructor. Keep the two body identities, selection and through-all termination. Check analytic geometry for an enclosed hole and one-side notches. Verify measured typed writes, refusals, CI, review and candidate execution.
Integrate geometric construction from [#249](https://github.com/TryUniCAD/Kit/pull/249) with [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). The original writer and [#476](https://github.com/TryUniCAD/Kit/pull/476) and [#477](https://github.com/TryUniCAD/Kit/pull/477) control campaign remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-GeneratedSweepSolid

Status is checking. [Task 365444672](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365444672) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-sweep-solid-01a2d14d`. [PR #995](https://github.com/TryUniCAD/Kit/pull/995) opened at `8cf6e6261e4832fb398fbfb11e3f702ae0411a3d` ([delivery 365452111](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365452111)). [Two strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedSweepSolid.md#evidence) reproduced the measured archives on Windows at `4e21496e3cd04649f68444e72a6516c6f3317965`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#994](https://github.com/TryUniCAD/Kit/pull/994) at `62e6fd3b9136e1e46eae321fc9f28b1f73ad61e9`.
Require exact shared regeneration including ghost wire ownership, strict SDK geometry, shape and density checks, refusal coverage and typed writes. Require scoped approval, CI and merge candidate execution.
Integrate geometric construction from [#238](https://github.com/TryUniCAD/Kit/pull/238) with [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). The original writer and [#245](https://github.com/TryUniCAD/Kit/pull/245) saved-file work remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-GeneratedBlockSolids

Status is checking. [Task 365436201](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365436201) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-block-solids-01a2d14d`. [PR #994](https://github.com/TryUniCAD/Kit/pull/994) opened at `8dca0966cf81fcb6ae69faad23d81533133f4ee4` ([delivery 365442284](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365442284)). [Four strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedBlockSolids.md#evidence) reproduced the measured archives on Windows at `bfadb98415abe4376391a333832291626acee1fb`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#993](https://github.com/TryUniCAD/Kit/pull/993) at `f4f66be9c21bcf79d29ba8b736d18340c592f52f`.
Match every generated stream and derive the correct solid, measures and body ownership on plain and equation-sized blocks and one-edge distance chamfers. Cover strict and design-only reads, replay, altered files, exact writes, review, CI and candidate execution.
Integrate geometric construction from [#240](https://github.com/TryUniCAD/Kit/pull/240) with the shared archive reader on [#811](https://github.com/TryUniCAD/Kit/pull/811), [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). Keep [#258](https://github.com/TryUniCAD/Kit/pull/258) independent. Their writer and saved-file scopes remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-GeneratedConicSolids

Status is checking. [Task 365422811](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365422811) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-conic-solids-01a2d14d`. [PR #993](https://github.com/TryUniCAD/Kit/pull/993) opened at `f6faf1d98efa3178911cf8dd542d41d1466eb384` ([delivery 365430516](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365430516)). [Four strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedConicSolids.md#evidence) reproduced the measured archives on Windows at `7ebf5db8c6b97e0fd4468d622a5a3a4e38e3917b`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#992](https://github.com/TryUniCAD/Kit/pull/992) at `c9f30b714835dace4cd4034d27c750c08c04f284`.
Require default strict SDK reads with exact topology, bounds, volume and centroid for five circle and three ellipse cases. Verify refusal of changed streams, raw extraction and changed readbacks. Retain the existing measured write guard. Shared candidate, approval and CI required.
Integrate geometric construction from [#237](https://github.com/TryUniCAD/Kit/pull/237) and [#239](https://github.com/TryUniCAD/Kit/pull/239) with the shared archive reader on [#811](https://github.com/TryUniCAD/Kit/pull/811), [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). Their writer and saved-file scopes remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-ConicProfileEdit

Status is checking. [Task 365407796](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365407796) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-conic-edits-01a2d14d`. [PR #992](https://github.com/TryUniCAD/Kit/pull/992) opened at `7d6fd7305bb7aaa7e8e6d7f730a4d6e24ab19116` ([delivery 365412898](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365412898)). [All four profile edits](../Changes/Commands/Parts/SolidworksConicProfiles.md#evidence) reproduced their independently generated archives and Kit JSON on Windows at `c100d3b105864d4810c8360c3960ba6ab770a9a3`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#991](https://github.com/TryUniCAD/Kit/pull/991) at `142557510246e3b2d675ca6ba89544b4b346d54f`.
Change the centre and driving convention of a circle or the centre, radii and orientation of a full ellipse. Reproduce the four existing measured archives and verify source integrity, independent geometry and refusal through shared integration, CI and review.
This SDK child uses [#987](https://github.com/TryUniCAD/Kit/pull/987) and [#988](https://github.com/TryUniCAD/Kit/pull/988). The [circle](../../re/solidworks/records/CircleBossWriter2026.md) and [ellipse](../../re/solidworks/records/EllipseBossWriter2026.md) constructors in #811 and #975 and the CLI on #976 remain separate.
Existing measured Front Plane profiles only. No native session reserved. B-rep work and new catalogue qualification stay open.

### B08-ChamferDistanceEdit

Status is checking. [Task 365394000](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365394000) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-chamfer-edit-01a2d14d`. [PR #991](https://github.com/TryUniCAD/Kit/pull/991) opened at `301d0e4a0980cda8c671f26983e72d43b5cb3bf8` ([delivery 365402089](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365402089)). [Both chamfer edits](../Changes/Commands/Parts/SolidworksChamferPairs.md#evidence) reproduced their independently generated archives and Kit JSON on Windows at `1ccd85dcf2db3cff79319100bb0e95b966a06a1b`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#990](https://github.com/TryUniCAD/Kit/pull/990) at `5a58cd0fe3dd18024fe8d0eafc4531be29edbb0e`.
[The two disclosed profiles](../../re/solidworks/records/ChamferWriter2026.md) share their block and edge. The first setback uses a different adjacent face in the second part.
Restore both disclosed chamfer projections from a change of distance mode and incident face. Require exact native archive hashes, source regeneration, independent geometry and refusal cases in shared integration, CI and review.
This SDK child uses [#987](https://github.com/TryUniCAD/Kit/pull/987) and [#988](https://github.com/TryUniCAD/Kit/pull/988). The writer on [#975](https://github.com/TryUniCAD/Kit/pull/975), CLI on [#976](https://github.com/TryUniCAD/Kit/pull/976) and the original [#240](https://github.com/TryUniCAD/Kit/pull/240) stay separate.
No native session or new catalogue qualification is claimed.

### B08-DepthEquationEdit

Status is checking. [Task 365374747](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365374747) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-depth-equation-01a2d14d`. [PR #990](https://github.com/TryUniCAD/Kit/pull/990) opened at `5af62a98382d52ad09cc15e0064015b6613e8019` ([delivery 365382728](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365382728)). [Both directions](../Changes/Commands/Parts/SolidworksDepthLink.md#evidence) matched the measured native digests and independent Kit JSON targets on Windows at `deeef0a1bbe2702cec00132abef73890cd2bc8f5`. The shared candidate is pending. Work on 2027-01-01 builds on [#989](https://github.com/TryUniCAD/Kit/pull/989) at `2c0c2f49689e72f33b2f8fb947a290e37a013a92`.
The [existing measured pair](../../re/solidworks/records/SizedRectangleWriter2026.md) has the same dimensions and locator with two different driver roles. [#258](https://github.com/TryUniCAD/Kit/pull/258) owns the original writer.
Link and release depth in editable Kit JSON while preserving original provenance. Verify both measured target hashes, source regeneration, changed drivers and rejection cases in shared integration, CI and review.
Offline SDK change only. No native session requested. No new writer, native or catalogue qualification.

### B08-GeneratedPartSdk

Status is checking. [Task 365297496](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365297496) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-generated-sdk-01a2d14d`. [PR #987](https://github.com/TryUniCAD/Kit/pull/987) opened at `e9b22ed6f25e0ae022d82d219b9c96a58eb2d6c9` ([delivery 365302019](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365302019)). Work on 2027-01-01 builds on [#985](https://github.com/TryUniCAD/Kit/pull/985) at `3e83703d1b9b9d5ce2e28186643f417cd6c43fe8` containing [#976](https://github.com/TryUniCAD/Kit/pull/976) at `a681d4a51f74c8e8803c706f35565389f0a25be6`.
Integrate the SDK routes from [#979](https://github.com/TryUniCAD/Kit/pull/979) and [#982](https://github.com/TryUniCAD/Kit/pull/982) at `ad84f2b289e969dcac4c0bcad24029a3ac9f733b` with the multi-family writer on this separate branch. Preserve their original delivery history and Stephen316's CLI ownership.
The Windows export from #988 at `dc95e39219cf2719df06c3ba1beaba883286cbae` using #987 at `6cdcd4c8dfd45b9d82b607e5adf62dce49ba30c9` stopped at the generic JSON guard for a measured through-all cut. Repair the qualified projection while retaining generic depthless refusals.
The [subsequent Windows export](https://github.com/TryUniCAD/Kit/commit/68b88329159550d83f6267e2475d5f4d813b8695) with `eeed1f80637054be59454adb6446e57cd1ce2485` from #987 reproduced the through-all measurement along with twelve other classic-compression outputs. This was an offline generation run.
Following [the API boundary failure on #979](https://github.com/TryUniCAD/Kit/actions/runs/53163386635/job/164629336150), move all concrete adapter selection and publication into qualified conversion. The revised branch needs its own checks and review.
Expose coherent driving-size edits, require canonical JSON and an exact measured file for each publication. Measured file and typed SDK round trips, coherent dimension edits and rejection coverage with integration, CI and review evidence.
No exclusive CAD resource requested. Candidate integration and native acceptance remain outstanding.

### B08-SW-ASSEMBLY-TESSELLATION

The reader verification swarm owns the SOLIDWORKS assembly inspection repair
on `codex/solidworks-assembly-tessellation`, delivered in [PR #404](https://github.com/TryUniCAD/Kit/pull/404).
The repair depends on the existing strict component resolution path and tracked
assembly controls. It omits returned meshes when the caller disables tessellation
and preserves the cached evidence required for source resolution.
The exit requires valid public SDK results for path, isolated bytes, and linked
assemblies, plus current revision CI and configured review. Three focused SDK
integration cases passed on Python 3.14.6. The bounded reviewer repair is owned by
jdharcourt under `Pr404QueueSecurity`: the shared recursive filter also clears mesh
references from embedded and linked embedded assembly definitions. Two additional
SDK/archive integration cases passed against the repaired checkout. Fresh revision
CI and configured review remain pending; merge-group acceptance remains separate.
[Change entry](../Changes/Solidworks/Inspection/Assemblies/SolidworksAssemblyTessellation.md)

### B10-RunDefaults

Codex owns the profile-independent catalogue shortcut on `codex/desktop-run-defaults`.
It depends on the installed CLI bridge and the explicitly selected trusted research checkout.
The [change entry](../Changes/Commands/SavedRunDefaults.md) defines configuration and limits.
Its exit requires actual installed-command checks without a shell profile, current-head CI and configured review.
[PR #290](https://github.com/TryUniCAD/Kit/pull/290) records the revision and verification evidence.
This child task does not claim the broader B10 usability exit or CAD conversion acceptance.
Native batch execution remains separately owned by [PR #288](https://github.com/TryUniCAD/Kit/pull/288).

### A08h-OwnedExit: SOLIDWORKS catalogue shutdown repair

Task `A08h-OwnedExit` is active in the [owning register](../Reference/Research/AutomationSteps.md#a08h-ownedexit-catalogue-capture-shutdown).
Codex owns the scoped repair on `codex/solidworks-capture-shutdown`, with
delivery in [PR #289](https://github.com/TryUniCAD/Kit/pull/289).
The exit requires licensed native replay of the failed P04 captures and batch
controls, normal process exits, independent reopen and dependent decoder
receipts, plus the applicable publication gates. Six previously failed
cut-extrude cases passed both native phases and ran the decoder. The
driving-dimension singleton passed after the standalone worker retried a
shutdown timeout. The combined probe passed the singleton on the first
attempt after the empty-session exit request. The final worker and batch
retry recovered the same case on a third fresh attempt after two timeouts.
The written-recipe geometry repair has separate delivery in
[PR #291](https://github.com/TryUniCAD/Kit/pull/291).

Task `A08h-CaseIsolation` consolidates the shutdown and thin-wall repair and
adds per-case catalogue rejection handling. Its exit requires real process
evidence that healthy sibling decoders can run when a bad bundle is withheld.
[Owning register](../Reference/Research/AutomationSteps.md#a08h-caseisolation)

### B04-SW2026-LOCAL-IMPORT-READBACK

The PR #121 takeover agent owns the strict local geometry reader extraction
on `codex/solidworks-local-import-readback`. It depends on the terminal fin
semantics in [PR #171](https://github.com/TryUniCAD/Kit/pull/171) and the typed
partition rules from [PR #121](https://github.com/TryUniCAD/Kit/pull/121).
Exit requires the public SDK integrations to verify both disclosed planar
solids and their native feature ownership and body counts. The accepted
revision must also pass the absent-history, mismatched-mark, wrong-owner,
and metadata controls.
[Change entry](../Changes/Solidworks/Inspection/Parts/SolidworksLocalBodyReadback.md)

### B04-SW2026-PARTITION-MARKS

The PR #121 takeover team owns this archive reader on
`codex/solidworks-partition-marks`. It reuses the active partition and
rollback validators delivered in [PR #172](https://github.com/TryUniCAD/Kit/pull/172).
Exit requires the selected and predecessor IDs, the validation-only API
result, and the guarded ownership and framing controls on the accepted revision.
Binding these IDs to individual feature records is a separate delivery.
[Change entry](../Changes/Solidworks/Archive/SolidworksPartitionMarks.md)

### B14-COMPANION-PUBLICATION

The PR #121 takeover agent owns this active destination-safety task. The
separate main-target PR from `codex/staged-companion-publication` extracts
the generic file publication correction from
[PR #121](https://github.com/TryUniCAD/Kit/pull/121).
It depends on the existing registry and staging directory next to the
destination. [Change entry](../Changes/Commands/CompanionPublication.md)

Exit requires revision-bound CI and review evidence. The registry integration
cases must preserve a concurrent companion file with replacement disabled
and restore earlier originals after a later backup fails.
[Integration cases](../../tests/Convert/Registry/RegistryRaceTests.py)

### B04-SW2026-PARTPROPS

The scoped literal text reader follows PR #178's typed configuration
directory. The takeover workstream owns [PR #183](https://github.com/TryUniCAD/Kit/pull/183).
The branch binds one saved active configuration, its physical streams
and the compatible literal property managers. Three strict public
source reads recover 23 values with their geometry intact. Two further
saved property sets retain their earlier geometry refusals. The
advanced baseline and 12 malformed variants keep the prior modeled
document. The shared registry refuses unsupported native property
state before a fresh projection or a JSON-to-JSON publication.
Interchange inspection retains the original diagnostic and provenance.
The legacy wheel fixture's empty text scopes use a complete structural
absence proof. The local #183 integration binds every literal result to
the complete `Config-0` codec in [PR #233](https://github.com/TryUniCAD/Kit/pull/233).
Five guarded physical framing variants and two separate owner contrasts
withhold all literal text and preserve the inspected model. Strict legacy and native inspections retain
their models while export respects the accepted portability gates.
A separate neutral snapshot with a modeled prism preserves its
inspection status and refuses publication in both SDK paths. Exit requires the
foundation on main, current review and native queue acceptance.
[Slice record](../../re/solidworks/records/LiteralPartTextReaderSlice2026.md)
[Change entry](../Changes/Solidworks/Inspection/Properties/SolidworksLiteralPartTextReader.md)

### B04-SW2026-PARTPROPS-EMPTY

Task `B04-SW2026-PARTPROPS-EMPTY` is checking. Stephen316 owns the bounded repair.
The Sol 6.1 repair session uses `codex/solidworks-empty-property-owner` in its isolated worktree.
Delivery: [PR #560](https://github.com/TryUniCAD/Kit/pull/560). The open [consolidation candidate #612](https://github.com/TryUniCAD/Kit/pull/612) retains this source and its unfinished exit; source delivery has not transferred.
The tested implementation commit is `a1ae7d408802ad489126581c37453209d33cdebe`.
Scope: admit a complete empty advanced property graph while retaining save provenance and all unsupported-owner refusals.
Dependencies: PR #121's recorded property grammar and [PR #554's guard acquisition](https://github.com/TryUniCAD/Kit/pull/554).
PR #554 retains its independent investigator delivery.

All 65 affected property and circle integration and process cases pass on the repair source.
The requested sealed roster has eight reserved cases; only two have independently verified captures in its pinned catalogue.
Six reserved cases remain unavailable for independent replay.
The isolated runtime replay resolves the guard in eight discovery archives and 15 archives from two qualified withheld cases.
It preserves all 649 native measurement matches and all unrelated source semantics.
Byte-verified native Docker source copies avoid the Windows mount startup delay without changing worker limits.
No native host or additional capture is owned by this child.

Exit: revision-bound decoder replay on all eight controls, preserved native matches and unrelated source semantics, required CI and configured review.
The existing document-properties project item remains In Progress.
Broader property semantics, writing and native conversion acceptance remain unfinished.
[Repair behavior and limits](../Changes/Solidworks/Inspection/Properties/SolidworksEmptyManagerAdmission.md)
[Research and confidence record](../../re/solidworks/PropertyResearch/EmptyManagerAdmission.md)

### B03-SW2026-ARCHIVE

The [archive evidence PR](https://github.com/TryUniCAD/Kit/pull/167) landed the
[exact-build research record](../../re/solidworks/records/Solidworks2026ArchiveCompatibility.md)
for the observed signature table, map handoff and count fields. The record
binds the build manifest and typed traces from [PR #121](https://github.com/TryUniCAD/Kit/pull/121).

B03's qualified comparisons and codecs and B04's portable writer remain
separate programme milestones. [PR #158](https://github.com/TryUniCAD/Kit/pull/158)
continues the programme scope defined in [PR #94](https://github.com/TryUniCAD/Kit/pull/94).

### B03-SW2026-ARCHIVE-CORE

The PR #121 takeover team owns the wire primitive extraction on
`codex/solidworks-archive-core` for a separate main-target delivery. It depends on
the exact-build archive evidence above and the
[pinned primitive rules](../../re/solidworks/records/ArchiveWirePrimitiveSlice2026.md).
Exit requires the synthetic process integration and the normal CI and review
gates on the delivered revision. Class descriptors, object maps and linked
stream integration have separate exits.
[Change entry](../Changes/Solidworks/SolidworksArchiveWirePrimitives.md)

### B03-SW2026-ARCHIVE-OBJECTS

The PR #121 takeover team owns the typed object and map extraction on
`codex/solidworks-archive-objects` for separate main-target delivery. It
depends on the [wire primitive PR](https://github.com/TryUniCAD/Kit/pull/173)
and the [pinned map evidence](../../re/solidworks/records/ArchiveObjectMapSlice2026.md).
Exit requires the linked graph process checks and the normal CI and review
gates on the delivered revision. Actual header and configuration stream
owners have separate exits.
[Change entry](../Changes/Solidworks/SolidworksArchiveObjectMaps.md)

### B03-SW2026-ARCHIVE-HEADERS

The PR #121 takeover team owns the standalone header extraction on
`codex/solidworks-archive-headers`. It depends on the
[typed object maps](https://github.com/TryUniCAD/Kit/pull/174) and
[pinned standalone header evidence](../../re/solidworks/records/StandaloneHeaderSlice2026.md).
Exit requires exact replay of both streams in the two tracked part controls,
including their distinct role test, and the normal CI and review gates.
Configuration binding, CMgr headers and inline Definition headers have
separate exits.
[Change entry](../Changes/Solidworks/SolidworksStandaloneHeaders.md)

### B03-SW2026-KEYWORDS-MODEL

The PR #121 takeover team owns the typed keyword row extraction on
`codex/solidworks-keyword-typed`. It depends on the accepted
[KeyWords framing](https://github.com/TryUniCAD/Kit/pull/181) and the
[field ownership record](../../re/solidworks/records/KeywordModelSlice2026.md).
Exit requires guarded independent wire assertions, XML readback, refusal
coverage, and revision-bound CI and review. Neutral graph projection and
part and assembly writer qualification have separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksTypedKeywordModels.md)

### B04-SW2026-CONFIG-ATOM-EMISSION

The PR #121 takeover team owns bounded kind-zero atom manager writing
on codex/solidworks-config-atom-codec. It uses the accepted atom record
reader and shared archive maps. Exit requires exact native record emission,
independent typed row and condition contrasts, guarded malformed cases,
and current revision queue and review evidence. Complete configuration
writing and native file admission have separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigAtomEmission.md)

### B04-SW2026-HISTORY-STREAMS

The PR #121 takeover team owns this standalone History and Biography
codec on `codex/solidworks-stream-history` for separate main delivery.
It reuses the archive body fields and the branch writer accepted in
[#199](https://github.com/TryUniCAD/Kit/pull/199).
Exit requires exact disclosed stream and map comparisons, independently
authored provenance and count cases, bounded refusals, and current
revision queue and review evidence. Complete part assembly and native
writer registration have separate exits.
[Change entry](../Changes/Solidworks/Archive/Metadata/SolidworksHistoryStreamCodec.md)

### B04-SW2026-DEFINITION

The PR #121 takeover team owns the ordinary part Definition codec on
`codex/solidworks-ordinary-part-definition`. The delivery depends on PR #199
for shared field actions. Guarded typed readback and fresh stream generation
have supporting evidence. Delivery requires current-revision CI and review.
Native qualification applies to a complete generated part.
[Change entry](../Changes/Solidworks/Archive/SolidworksOrdinaryPartDefinition.md)

### B04-SW2026-PART-DEFINITION-VIEW

The PR #121 takeover team owns the saved document view reader on
`codex/solidworks-saved-part-view`. Its complete Definition boundary comes
from [PR #205](https://github.com/TryUniCAD/Kit/pull/205). Exit requires the
same orientation and pan/zoom values on the pinned parts, guarded
orthographic refusals, and current revision review and queue evidence.
Session window selection and public presentation transfer have separate exits.
[Change entry](../Changes/Solidworks/Inspection/Presentation/SolidworksSavedPartView.md)

### B04-SW2026-CONFIG-UNITS

The PR #121 takeover team owns this unit-table reader on
`codex/solidworks-config-unit-tables` for separate main delivery. It reuses
the [typed maps](../../re/solidworks/records/ArchiveObjectMapSlice2026.md) and
[body field and counted row codecs](../../re/solidworks/records/BodyValueSlice2026.md).
Exit requires measured record and map identity for the disclosed ladder
and concave parts, invalid frame and owner refusals through the queue
processes, and current revision review and CI. The remaining executors,
configuration owners and full physical `Config-0` admission have separate
exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigUnitTables.md)

### B04-SW2026-CONFIG-MEMBERS

The PR #121 takeover team owns the next bounded configuration extraction
on `codex/solidworks-config-member-fields`. It follows the shared body
executor and unit-table work in [PR #185](https://github.com/TryUniCAD/Kit/pull/185).
Exit requires exact relation and feature color member readback from the
disclosed controls, independently authored repeated rows and class map
cases, and current revision review and CI. The remaining configuration
layouts and complete physical admission have separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigMemberFields.md)

### B04-SW2026-CONFIG-FIELD-ACTIONS

The PR #121 takeover team owns the bounded branch, virtual and fixed
field read extraction on `codex/solidworks-config-field-actions` for
separate main delivery. It depends on the unit-table and relation and
color member readers. Exit requires the two disclosed part controls,
the guarded invalid record cases and current revision queue and review
evidence. Full configuration admission and write coverage have separate
exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigFieldActions.md)

### B04-SW2026-CONFIG-FIELD-MODES

The PR #121 takeover team owns the shared field modes and bounded
layout extraction on `codex/solidworks-config-field-modes`. It depends
on the accepted body and ModelHeader primitives and shares its
normalization path with the scene and atom slices. Exit requires
exact physical leaf and normalized word reads, independent authored
branch and repeat checks, and current revision review and CI.
Directly owned bodies and whole configuration admission follow
separately.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigFieldModes.md)

### B04-SW2026-CONFIG-VIEWS

The PR #121 takeover team owns this bounded `moView_c` reader on
`codex/solidworks-config-view-context`. It depends on the shared
member reader and field actions from #187. Exit requires both disclosed
view groups, the authored archive state and refusal cases, and current
revision queue and review evidence. Full configuration admission,
annotation view owners and populated presentation lists retain separate
exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigViewRecords.md)

### B04-SW2026-CONFIG-ANNOTATION-FRAMES

The PR #121 takeover team owns the configuration detailing defaults and
tolerance frame slice on `codex/solidworks-config-annotation-frames` for
separate main delivery. It depends on the admitted part/ModelHeader map,
formatting records and shared field actions. Exit requires the two tracked
archive replays, guarded owner refusals, and current-revision review and CI.
Annotation views, populated tolerance owners and complete configuration
admission have separate dependencies.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigAnnotationFrames.md)

### B04-SW2026-CONFIG-THREAD-MARK

The PR #121 takeover team owns this bounded thread and mark read
extraction on `codex/solidworks-config-thread-action` for separate main
delivery after the configuration field-action slice. Exit requires
the exact native record and map handoffs, guarded signed-word and
invalid record cases, and current revision queue and review evidence.
Populated thread maps and complete configuration support have separate
exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigThreadMarks.md)

### B04-SW2026-CONFIG-SECTIONS

The PR #121 takeover team owns this scoped reader on
`codex/solidworks-config-section-framing`. It reuses the shared body
executor, standalone model header and inherited maps. Exit requires the
physical section bounds, true direct alias and empty ghost owner for both
tracked model controls, guarded framing refusals and current revision review
and queue evidence. Complete section bodies, broader context and public
configuration admission retain separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigSections.md)

### B04-SW2026-ASSEMBLY-DEFINITION

The PR #121 takeover team owns the ordinary version-19000 assembly
Definition stream on `codex/solidworks-assembly-definition`. It depends on
[PR #205](https://github.com/TryUniCAD/Kit/pull/205) for the shared Definition
framing and field codecs. Delivery requires exact scoped stream replay and
fresh-process control results, configured review and native queue acceptance.
Assembly composition and public writing have separate exits.
[Change entry](../Changes/Solidworks/Archive/Assembly/SolidworksAssemblyDefinitionCodec.md)

### B04-SW2026-CONFIG-SECTION-EMISSION

The PR #121 takeover team owns the bounded writer actions on
`codex/solidworks-config-section-emission` for separate main delivery.
They depend on the accepted section reader, standalone header selection
and shared typed body writer. Exit requires the two authored sibling
frames, exact pinned ghost payload comparisons, guarded refusals and
current revision review and queue evidence. Full Config-0 generation
and native admission have separate exits.
[Change entry](../Changes/Solidworks/Archive/Configuration/SolidworksConfigSectionEmission.md)

### B04-SW2026-ASSEMBLY-HEADER-ALIASES

The PR #121 takeover team owns the shared direct header action on
`codex/solidworks-assembly-direct`. It depends on section emission from
[PR #216](https://github.com/TryUniCAD/Kit/pull/216) and the linked reader.
Exit requires matching alias order and object identity in the guarded
assembly actions, retained part behavior, and current revision review
and queue evidence. Complete assembly configuration, mate, and native
document generation have separate exits.
[Change entry](../Changes/Solidworks/Archive/Configuration/SolidworksAssemblyHeaderAliases.md)

### B04-SW2026-CONFIG-HEADER-LINK

The PR #121 takeover team owns the bounded part header handoff on
`codex/solidworks-config-model-header-link` for separate main delivery.
It depends on the standalone header and typed archive map codecs.
Exit requires exact named ModelHeader selection, preserved object
identities at the part's lightweight boundary, malformed physical
prefix refusals and current revision queue and review evidence.
Complete configuration admission and the property owner's physical
link remain separate work.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigHeaderLink.md)

### B04-SW2026-FRESH-PART-HEADERS

The PR #121 takeover team owns the fresh ordinary part header graphs
on `codex/solidworks-fresh-part-headers` for separate main delivery.
The slice uses the accepted standalone Header, CMgrHdr2 and direct
ModelHeader map rules. Exit requires independent wire and ownership
comparisons, existing fixture parity, review and queue evidence.
Linked part emission and public writer admission have separate exits.
[Construction evidence](../../re/solidworks/records/FreshPartHeaders2026.md)

### B04-SW2026-CONFIG-LW-MATERIAL

The PR #121 takeover team owns the ordinary material and model-data
read slice on `codex/solidworks-config-material-owners`. It uses
the accepted part header handoff and lightweight node grammar.
Exit requires both measured suffixes and map identities, guarded
authored contrasts and refusals, and current revision review and queue
evidence. Complete configuration admission and material assignment
retain separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigMaterialOwners.md)

### B04-SW2026-CONFIG-CACHES

The PR #121 takeover team owns the bounded part cache reader on
`codex/solidworks-config-caches` for separate main delivery. It depends
on the shared body field, counted row and branch readers. Exit requires
the disclosed mass and empty bounds intervals, malformed record
refusals and current revision queue and review evidence. Populated
bounds ownership and complete physical `Config-0` admission have
separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigCaches.md)

The complementary emitter on `codex/solidworks-config-cache-writing` uses
the accepted shared body writer and cache owner rules. Exit requires exact
saved field replay, independent one- and two-slot emission, preserved
maps and current revision review and queue evidence. The prepared scope
covers empty bounds only.
[Cache emission](../Changes/Solidworks/Archive/Configuration/SolidworksConfigCacheWriting.md)

### B04-SW2026-CONFIG-ATOMS

The PR #121 takeover team owns this bounded part atom reader on
`codex/solidworks-config-atom-manager`. It uses the typed maps, header
objects and accepted concept fields. Exit requires both disclosed
manager and producer identities, guarded signed state and rejection
cases, and current revision queue and review evidence. Inline bodies,
handle modes and full configuration admission retain separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigAtomManager.md)

### B04-SW2026-ORDINARY-CONFIG

The #121 takeover team owns the ordinary Config-0 graph on
codex/solidworks-ordinary-config-graph. It combines the accepted part
ModelHeader, section, unit, member, scene and annotation owners with the
remaining ordinary model rules. Four disclosed files reproduce the
complete physical stream. The guard rejects truncated sections and
wrong unit owner aliases. Current review and queue acceptance govern the
archive delivery. The literal property call site and published native
part writer use separate deliveries.
[Ordinary graph evidence](../../re/solidworks/records/OrdinaryPartConfigGraph2026.md)

### B04-SW2026-CONFIG-FINISH-HELPER

The PR #121 takeover team owns the bounded surface-finish reader
on `codex/solidworks-config-finish-delivery`. It uses
the accepted character format and ordinary part/ModelHeader map.
It reuses the annotation helper declaration from accepted PR #226.
Exit requires the guarded part replays, authored wire and map contrast,
current-revision review, and applicable CI.
[Dependency PR #226](https://github.com/TryUniCAD/Kit/pull/226) ·
[Change entry](../Changes/Solidworks/Archive/Configuration/SolidworksConfigFinishHelpers.md)

### B04-SW2026-CONFIG-FONT-FIELDS

The PR #121 takeover team owns this bounded reader on
`codex/solidworks-config-annotation-font` for separate main delivery.
It reuses the accepted scalar, text and embedded field readers and the
part header handoff. Exit requires exact native field and map comparisons,
guarded malformed cases and current revision queue and review evidence.
The composed label, annotation and detail definitions have separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigFontFields.md)

### B04-SW2026-CONFIG-LABEL-FIELDS

The PR #121 takeover team owns this bounded reader on
`codex/solidworks-config-label-fields` for separate main delivery.
It depends on the shared embedded field reader and the font and width
layouts. Exit requires exact comparisons of the full label group in
both disclosed parts, signed condition contrasts, refused active layer
objects, and current revision queue and review evidence.
Concrete layer ownership and full physical Config-0 have separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigLabelFields.md)

### B04-SW2026-CONFIG-SCENE

The PR #121 takeover team owns this bounded scene and light
normalization reader on `codex/solidworks-config-light-actions`.
It follows the ordinary feature-action and thread record slices.
Exit requires both physical part scene profiles, exact archive
ownership, the authored normalization contrast, invalid record cases
and current revision queue and review evidence. Broader presentation
and complete configuration admission retain separate exits.
[Change entry](../Changes/Solidworks/Archive/SolidworksConfigSceneRecords.md)

### B08-SW2026-TERMINAL-FIN

The PR #121 takeover agent owns this active reader compatibility task.
The separate main-target PR from `codex/solidworks-terminal-fin` extracts
the current Parasolid fin traversal correction. It depends on the existing
decoder and the disclosed L1 native fixture.
[Change entry](../Changes/Solidworks/Inspection/Model/SolidworksCurrentFinOrientation.md)

Exit requires revision-bound CI and review evidence. The strict public
reader must preserve the disclosed closed shell and positive signed volume.
A separately locked capsule passes the current rule and fails the older
semicircle traversal. Its signed volume and area match the fresh native
reference. [Fixture and comparisons](../../re/solidworks/records/SolidworksCurrentFinOrientation2026.md)

### Fusion schemas

The [saved-document coverage record](../Changes/Fusion/Records/FusionSavedDocumentCoverage.md#remaining-boundaries)
identifies 48 missing class schemas: 14 older versions and 34 absent classes.
These affect older documents, PCB data, assembly constraints, appearance overrides and browser features.
The general decoding programme is related, but its current A05 scope does not explicitly promise all 48 schemas.
Track a scoped child under B06 and PR #94's expansion register before claiming implementation.
Do not count rejected, deliberately inconsistent research files as missing production support without inspecting their cause.

### Fusion configurations

The [configuration model boundary](../Reference/Research/FusionDataModel.md#configurations)
supports only the observed empty configuration sidecars.
Populated tables, rules, rows and cells remain unknown.
The inspected account cannot author configured controls because of a licence restriction.
Obtain independent configured controls through an authorized account before deriving the grammar.
This is B07 expansion work within PR #94's broad plan, not a completed or actively claimed A05 deliverable.

### Other native formats

The NX, CATIA and Creo implementation PRs closed without merging on 2026-11-16.
Their work on containers, retained payloads and bounded geometry remains research evidence for scoped A16 child claims. Each claimed route requires independent native acceptance after A13 and A15. [NX #115](https://github.com/TryUniCAD/Kit/pull/115), [CATIA #116](https://github.com/TryUniCAD/Kit/pull/116), [Creo #117](https://github.com/TryUniCAD/Kit/pull/117)
Rhino and standalone AutoCAD have no matching implementation PR in the inspected inventory.
They still belong to the broader A16 expansion scope and require explicit child claims.

### Drawings and assemblies

SOLIDWORKS dimension decoding is already covered by PR #149.
Its description explicitly excludes dimension rewriting.
Fusion's [drawing acceptance record](../Reference/Operations/FusionDrawingAcceptance.md)
records authored-drawing loadability and other acceptance gaps.
PR #151's local design export is a separate persistence experiment, not complete drawing or cross-format acceptance.
PR #121's public assembly research also remains separate from production assembly conversion qualification.

## Existing PR inventory

All rows were open at inspection. The contact is the observed GitHub author.
Inspect the current diff and owning register because a PR description can lag its implementation.
No row below declares readiness, successful queue acceptance or permission to merge.

| PR                                                | Contact                                       | Delivery boundary and remaining distinction                                                                                             | Observed head                                                                                 |
| ------------------------------------------------- | --------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| [#94](https://github.com/TryUniCAD/Kit/pull/94)   | Stephen316; individual owners in its register | Research controller, workers, readers and planned conversion programme. Broad future scope is not active implementation of every gap.   | [25d9104c](https://github.com/Stephen316/Kit/commit/25d9104cebfa2106e0f950cc01c49b9b61d0c879) |
| [#108](https://github.com/TryUniCAD/Kit/pull/108) | odinglyn0                                     | Historical bounded SOLIDWORKS family/writer work and drawing reads. Reconcile with the current recorded-payload ban before integration. | [0ccac121](https://github.com/TryUniCAD/Kit/commit/0ccac1215c7df1d5e6015ca31a1a839618d66508)  |
| [#115](https://github.com/TryUniCAD/Kit/pull/115) | odinglyn0                                     | NX native adapter and ongoing grammar/authoring work. Container reconstruction is distinct from complete editable conversion.           | [1cf32597](https://github.com/TryUniCAD/Kit/commit/1cf32597e597a050c8a16cece42672e214308c6e)  |
| [#116](https://github.com/TryUniCAD/Kit/pull/116) | odinglyn0                                     | CATIA native BRep and parametric investigation. Full feature history and target acceptance remain distinct requirements.                | [b498e5a0](https://github.com/TryUniCAD/Kit/commit/b498e5a08e9132638a784a0b6b7b6710cafb7ed6)  |
| [#117](https://github.com/TryUniCAD/Kit/pull/117) | odinglyn0                                     | Creo PSB adapter and ongoing semantic/authoring research. Inspect its diff beyond the initial replay description.                       | [dafae525](https://github.com/TryUniCAD/Kit/commit/dafae5254bf8de910042e98a779df6419bf72d35)  |
| [#120](https://github.com/TryUniCAD/Kit/pull/120) | Stephen316                                    | Publishes historical SOLIDWORKS decode evidence and corrects licensing documentation. Runtime ports remain separate.                    | [89bb7b32](https://github.com/TryUniCAD/Kit/commit/89bb7b32759f3ca00a1abed733761ff3f70ab98d)  |
| [#121](https://github.com/TryUniCAD/Kit/pull/121) | odinglyn0                                     | Generative SOLIDWORKS 2026 research, controlled native part acceptance and assembly investigation. Production writing remains disabled. | [be866502](https://github.com/TryUniCAD/Kit/commit/be866502bf5c7d1caea488cbf9087f8d01099a40)  |
| [#124](https://github.com/TryUniCAD/Kit/pull/124) | odinglyn0                                     | Authored SOLIDWORKS metadata constructors. Component evidence does not establish a complete writer.                                     | [e0724fc5](https://github.com/TryUniCAD/Kit/commit/e0724fc50d13012c62eab9b13546b53b90f18556)  |
| [#148](https://github.com/TryUniCAD/Kit/pull/148) | odinglyn0                                     | Fusion journal live-topology evidence. Its stated scope excludes PrismHistory and full topology graph reconstruction.                   | [74935fb1](https://github.com/TryUniCAD/Kit/commit/74935fb13c2f7f7aab79e028c9515bd5acc3270d)  |
| [#149](https://github.com/TryUniCAD/Kit/pull/149) | odinglyn0                                     | SOLIDWORKS drawing dimension parameter decoding. It does not rewrite dimensions.                                                        | [d08040da](https://github.com/TryUniCAD/Kit/commit/d08040da58e2907e6ab0c7abb3e19fcba5906b6f)  |
| [#150](https://github.com/TryUniCAD/Kit/pull/150) | odinglyn0                                     | Bounded removal of historically flaky pending-gate cases. It does not qualify CAD conversion.                                           | [3c92c155](https://github.com/TryUniCAD/Kit/commit/3c92c15575cb807a1c118765d3a2bb7c0925dd7e)  |
| [#151](https://github.com/TryUniCAD/Kit/pull/151) | odinglyn0                                     | Fusion design import, local native export and Kit readback. Cloud save and broader acceptance remain separate.                          | [c4d7173d](https://github.com/TryUniCAD/Kit/commit/c4d7173d0f5ddb570470af493050d27107e146fe)  |

### A08i-ThinWall

The SOLIDWORKS catalogue correction passed source-pinned wall-side checks,
independent reopen and decoder execution for the three written cases.
Portable semantic findings remain open.
[Delivery PR #291](https://github.com/TryUniCAD/Kit/pull/291)
[Owning register](../Reference/Research/AutomationSteps.md#a08i-thinwall)

## Choose and maintain a task

1. Read the task, dependencies, current PR diff and owning register.
2. Refresh GitHub state and exact head revisions.
3. Confirm whether the work is active, broadly planned or available.
4. Record the owner and precise scope before implementation.
5. Use the existing programme PR when its explicit ownership rule applies.
6. Otherwise open the task's own isolated PR under repository policy.
7. Record the dependency or evidence gap when blocked.
8. Link revision-bound evidence before marking the exit condition complete.
9. Update the roadmap when the production boundary or milestone changes.

When a PR merges, retain its evidence link and record the merge SHA.
When a PR closes without merging, record its replacement or return the task to planning.
Do not erase required coverage merely because an implementation was removed.
Keep remaining gaps, parked tasks and limitations visible.

## Immediate handoff

`A06g-BulkDecodedComparison` delivered the standalone command in [PR #273](https://github.com/TryUniCAD/Kit/pull/273), merged as `12b98c78`.
It depends on the existing semantic comparator and codec and reads decoded JSON without running either decoder.
The [owning register](../Reference/Research/AutomationSteps.md#a06g-bulkdecodedcomparison-standalone-bulk-command) links the final process evidence and queue acceptance.
The [change entry](../Changes/Research/Readers/Comparison/BulkDecodedComparison.md) records the qualification limits.
The installed comparison command and unified folder are separate work in [PR #275](https://github.com/TryUniCAD/Kit/pull/275).
The production writer snapshot records the measured [.SLDPRT part scope](../Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md). The cross-format milestones remain open.
[B10-MeasuredPartJson](#b10-measuredpartjson) tracks [CLI transport](../Changes/Commands/Parts/SolidworksMeasuredJson.md) within that existing profile. Catalogue qualification is unchanged.

The next critical-path task is B02: fresh native Fusion readback and paired semantic qualification on PR #94.
The inspected register names that missing evidence before A06 can qualify its graph comparisons.
Check that register again before running or claiming anything.
The next independent available task is B01, followed by B10/B11 work that can use already qualified examples.
No new research implementation, application run, user evaluation or conversion qualification is claimed by this planning change.

## Prepared encoder input replay

The shared encoder worker owns [A13a-FusionPreparedInputs](../Reference/Research/AutomationSteps.md#a13a-fusionpreparedinputs-per-role-fusion-writer-input-replay).
[PR #305](https://github.com/TryUniCAD/Kit/pull/305) adds per-role Fusion writer JSON to the existing research pipeline within the constrained constructor scope.
[PR #303](https://github.com/TryUniCAD/Kit/pull/303) records Fusion saved-cuboid writer research with observed same-source replay.
[PR #304](https://github.com/TryUniCAD/Kit/pull/304) records SOLIDWORKS native evidence for a separate, source-free candidate with one Top annotation view.
Both format tasks still require complete source admission and independent native acceptance for their wider scopes.

## Encoder follow-up research

The Fusion worker owns [A05c-FusionSavedCuboid20261125](../Reference/Research/AutomationSteps.md#a05c-fusionsavedcuboid20261125-vendor-resaved-cuboid-reading-and-writing).
[PR #299](https://github.com/TryUniCAD/Kit/pull/299) is checking the read-only reader for the scoped vendor-resaved constrained cuboid family.
Saved-graph writing and independent held-out native verification remain open.
The SOLIDWORKS worker owns [A12b](../Reference/Research/AutomationSteps.md#a12b-vendor-authored-blind-boss-admission).
The task covers vendor-authored blind bosses and requires complete source semantics, archive-free JSON, and independently measured native output.
The shared encoder worker owns [A08d-FileScopeAttribution](../Reference/Research/AutomationSteps.md#a08d-filescopeattribution-stream-provenance-for-strict-fusion-inputs).
Delivery is [PR #298](https://github.com/TryUniCAD/Kit/pull/298).
The task corrects physical stream coverage reporting for strict Fusion reads and keeps the existing native qualification requirements.
These follow-ups depend on the [bounded round-trip work in PR #297](https://github.com/TryUniCAD/Kit/pull/297).

## Native sketch ownership and blind boss evidence

The shared encoder worker owns [A06d-NativeSketchOwnership](../Reference/Research/AutomationSteps.md#a06d-nativesketchownership-saved-solidworks-sketch-ownership-in-comparison).
[PR #302](https://github.com/TryUniCAD/Kit/pull/302) adds reader-reported native sketch ownership to comparison reports. Independent semantic qualification remains required.
[PR #300](https://github.com/TryUniCAD/Kit/pull/300) is the research evidence delivery for [A12b](../Reference/Research/AutomationSteps.md#a12b-vendor-authored-blind-boss-admission).
Whole-source admission, writing, and measured native acceptance remain open.

## Shared research queue coordination

Task `A08b-SharedQueue` is active in the [owning register](../Reference/Research/AutomationSteps.md#a08b-sharedqueue-shared-research-requests-and-advice-budgets).
Codex owns `codex/shared-research-queue`; delivery is [PR #272](https://github.com/TryUniCAD/Kit/pull/272).
Dependencies are the existing controller, supervisor, priority scheduler and optional advisor integration.
The scope is shared local job requests, duplicate suppression, resource-aware admission, obsolete-work cancellation and shared advisor budgets.
The exit requires process-boundary concurrency and recovery evidence and current-head PR readiness.
This work changes research scheduling only; B02, B03, B05 and native conversion acceptance remain open.

## Native feature ladder evidence follow-up

Task `A08h-Ladders2026` is a scoped evidence publication under the [owning register](../Reference/Research/AutomationSteps.md#a08h-ladders2026-native-campaign-evidence).
Codex owns packaging on `feat/deterministic-campaign-20261122`; delivery PR is [#263](https://github.com/TryUniCAD/Kit/pull/263).
Dependencies are merged PRs #158 and #207 and the licensed native workers.
The exit requires a verified corpus manifest, sanitized records, explicit failure outcomes, and current-head publication readiness.
The [campaign summary](../../re/FeatureLadders2026/README.md) does not change the production snapshot or close B02, B03, B05 or B13.
Native recovery and semantic qualification remain blocked as recorded in that package.

## Bounded Fusion rectangle reader follow-up

Task `A05-RectangleRecovery` is active under the [automation register](../Reference/Research/AutomationSteps.md#a05-rectanglerecovery-bounded-reader-qualification).
Codex owns the bounded unconstrained reverse-XY and positive-YZ reader work on `fix/native-rectangle-qualification-20261122`.
Delivery PR is [#265](https://github.com/TryUniCAD/Kit/pull/265); current-head CI and configured review are pending. Queue candidate `06b002441448d2e961629215cdc09768ea8b1530` passed the original Windows fixture path but was rejected after the combined policy/native job exhausted its ten-minute deadline. The [scheduling repair](../Changes/Ci/NativeCompatibilityScheduling.md) preserves all paths and adds the user-authorized twelve-minute shard buffer; fresh queue acceptance remains required. Dependencies are merged PR #263, the strict reader, and independent licensed controls.
The exit requires numerical source comparison, public SDK and CLI replay, retained refusal coverage, shared-suite integration, and current-head CI and review.
Native writing and full conversion acceptance remain open. SOLIDWORKS host recovery is separate.

## A05c-FusionOffsetReader20261127 source-reader promotion

Codex owns the bounded signed-offset circular reader extension on `feat/fusion-offset-sdk-reader-20261127`.
The [owning child](../Reference/Research/AutomationSteps.md#a05c-fusionoffsetreader20261127) records scope, dependencies, evidence and exit conditions.
It promotes qualified XY source inspection through the existing SDK and CLI, with five distinct owned parameters and the existing full native body proofs.
Read-only publication and conversion guards remain enforced; B02–B05 target acceptance and broader frame/feature support remain unfinished.
Delivery is [PR #396](https://github.com/TryUniCAD/Kit/pull/396); the [change entry](../Changes/Fusion/Readers/FusionOffsetStartReader.md) supplies usage and limitations.

The queue repair preserves PR #395 as a separate source-evidence delivery and relocates this reader entry without changing its stable anchor or read-only acceptance boundary.

## Recovered SOLIDWORKS native ladder evidence

Task `A08h-LadderRecovery` was published through the [owning register](../Reference/Research/AutomationSteps.md#a08h-ladderrecovery-recovered-native-corpus).
Codex published the evidence on `feat/solidworks-ladder-recovery-20261122`; delivery PR [#267](https://github.com/TryUniCAD/Kit/pull/267) merged as `b9b9430ac3ce09afb171183cfc778878be90bfdb`.
The [package](../../re/solidworks/FeatureLadderRecovery/README.md) preserves 111 complete-batch strict decodes and two original failed-batch salvages.
The archived reports retain 96 incorrect top/right placements.
The separately scoped [principal-plane reader repair](../Changes/Solidworks/Inspection/Parts/SolidworksPlanePlacement.md) now matches all 144 native ladder centroids in full and design-only reads.
The exit requires verified hashes, sanitized records, retained failed attempts, explicit semantic gaps and current-head publication readiness.
Dependencies are merged PR #263, the research controller and native source measurements. No production conversion boundary changes.

## Decimal native placement evidence for B02–B05

Task `A08h-Placement20261123` is owned by Codex in the [automation register](../Reference/Research/AutomationSteps.md#a08h-placement20261123-decimal-native-reader-evidence), with delivery PR [#274](https://github.com/TryUniCAD/Kit/pull/274).
The [fresh scope](../../re/NativePlacement2026/README.md) settled 48 native attempts and 255 strict committed-file replays. Capture is incomplete: 47 full batches plus two saved files from one COM failure yield 143 of 144 planned native inputs.
Main retains 45 measured SOLIDWORKS placement mismatches. The separately owned [PR 270](https://github.com/TryUniCAD/Kit/pull/270) candidate passes 138 fresh source comparisons; [PR 269](https://github.com/TryUniCAD/Kit/pull/269) receives fresh decimal evidence for XZ and reverse-YZ refusals. Those contributions remain revision-bound and separate from production readiness.
Dependencies are merged PRs #263/#265/#267, the existing controller and licensed source measurements. Publication exits on verified hashes, honest failure/semantic accounting and fresh CI/review. Existing writer ownership, including [PR 121](https://github.com/TryUniCAD/Kit/pull/121), remains separate; no donor writer is restored. B02/B03/B04/B05 remain unfinished and the production conversion boundary does not change.

## Principal-plane reader placement repair

Task `A04-PlanePlacement` is offline verified in the [owning register](../Reference/Research/AutomationSteps.md#a04-planeplacement-timestamp-independent-principal-references).
Codex owns `codex/solidworks-plane-placement`, based on main `9e2049c73028b8f4d00d142a35a3fb42f1c23b92`.
Delivery is [PR #270](https://github.com/TryUniCAD/Kit/pull/270), authorized for publication on 2026-11-23.
Dependencies are merged PRs #263 and #267 and their unchanged native source observations.
The bounded exit requires correct public-reader placement, timestamp variability, malformed-reference guards, and unchanged older part output.
The [change entry](../Changes/Solidworks/Inspection/Parts/SolidworksPlanePlacement.md) records the completed offline checks.
Review and queue follow-ups require explicit refusal of unsupported sketch rotations and contradictory principal identities, while preserving origin owner fallback.
Fresh revision-bound shared-suite and merge-group verification remain pending for these follow-ups.
Fresh native acceptance, the broader typed scene path, and cross-format conversion remain unqualified.

## Automatic SOLIDWORKS paired-case batching

Task `A08h-PairedBatch` is owned by Codex on `codex/solidworks-capture-batching`.
The [owning register](../Reference/Research/AutomationSteps.md) records automatic P01–P05 batching through the existing native runner.
Dependencies are catalogue authoring, native ownership, and accepted controller artifacts.
Delivery is [PR #288](https://github.com/TryUniCAD/Kit/pull/288).
Source `231ffae38c7a9ca83705c6705e7d382d05c1e208` passed the measured three-case native batch with two normal process exits and three automatically completed decoder jobs.
Current-head publication checks and configured review are tracked in the delivery PR. Merge-group acceptance remains separate.
The exit requires measured batch session reuse, independent reopening, per-case decoder receipts, and current-revision CI and configured review.
The [change entry](../Changes/Research/Supervisor/Catalogue/PairedCaseBatching.md) retains verification limits.
Production decoding and conversion qualification remain open.

## Circular rim fillet qualification packs

`A08h-RimFillet20261125` is a checking B06 child owned by Codex on `feat/native-conversion-campaign-20261125`.
The [register](../Reference/Research/AutomationSteps.md#a08h-rimfillet20261125-circular-rim-fillet-readwrite-packs) records dependencies and delivery.
The [pack](../../re/Fusion/RimFilletPack/README.md) provides source-free writer acceptance and executable typed read/write regressions.
The seven original snapshot-width refusals are retained; a width-preserving repair now passes 22 typed/native comparisons. All public neutral conversion refusals remain open. Delivery is [PR #301](https://github.com/TryUniCAD/Kit/pull/301). The production boundary and PRs #121/#297 remain unchanged.

## A08h-FusionOffsetStart20261127 research evidence

Codex owns signed OffsetStart and independent unequal two-sided circular extrusion evidence on `feat/fusion-offset-start-20261127`.
The [owning child](../Reference/Research/AutomationSteps.md#a08h-fusionoffsetstart20261127) records dependencies, exclusive native-resource coordination and exit conditions.
The [package](../../re/Fusion/OffsetStart20261127/README.md) retains native sources, first/second/offset roles, strict refusals and fresh-process observations.
Delivery is [PR #395](https://github.com/TryUniCAD/Kit/pull/395); B02–B05 and the supported production boundary remain unchanged.
Keep the existing child claim until Planning PR #392 is integrated and its stable scope links can be regenerated.

## A08h-FusionTwoSidedDraft20261127 research evidence

Codex owns independently drafted two-sided circular Fusion extrusion evidence on `feat/fusion-two-sided-draft-20261127`.
The [owning child](../Reference/Research/AutomationSteps.md#a08h-fusiontwosideddraft20261127) records dependencies, native-resource ownership and exit requirements.
The [package](../../re/Fusion/TwoSidedDraft20261127/README.md) preserves native sources, signed parameter roles, strict refusals and separate fresh-process witnesses.
Delivery: [PR #394](https://github.com/TryUniCAD/Kit/pull/394). B02–B05 and the supported production boundary remain unchanged.
The existing child claim is retained while the Planning register remains a separate unmerged delivery.

## B01-SupportMatrix: consolidate existing support evidence

Codex owns `feat/project-next-steps-20261127`, based on main `1619f00bf532caad262d1557bd69281179e5c497`.
Scope: the [project-wide support matrix](../Reference/Operations/SupportMatrix.md), reusing existing catalogues and acceptance records.
Dependencies: current public contracts, production source, automation ownership and PR #368's separately owned SOLIDWORKS census.
Delivery: [PR #375](https://github.com/TryUniCAD/Kit/pull/375).
The scoped snapshot is published for checking; unresolved version/type choices remain follow-up work.
Exit: every roadmap family and directional route has an explicit status, source evidence or named gap, plus current-head CI and configured approval.
Unresolved vendor-version promises remain open; B12 acceptance and native conversion work are not completed by this register.
See the [change entry](../Changes/Planning/SupportMatrix.md).

## B10-FormatDiscovery: focused CLI format lookup

Codex CLI worker owns `feat/b10-cli-usability-20261127`.
Scope: `kit formats [FORMAT]` lookup by primary identifier or alias, visible text aliases and unknown-format recovery.
Dependencies: existing registry discovery and its unchanged JSON list schema.
Delivery: [PR #376](https://github.com/TryUniCAD/Kit/pull/376).
Exit: real-process discovery/refusal coverage, current-head CI and configured approval.
Queue repair: preserve the intended text reminder and update directional CLI coverage to assert all three lines and directional aliases.
The directional-format file and focused CLI process cases pass locally under explicit repair authorization.
Remote PR checks and merge-group acceptance remain distinct evidence.
Representative-user workflow evaluation and the broader B10 exit remain open.

## B10-MeasuredPartJson

The independent CLI scope covers the Kit JSON leg between two already measured, Kit-generated SOLIDWORKS part controls.
The tracked goal spans all 585 SOLIDWORKS catalogue entries. No entry gains qualification from this work.
B10 remains available for other CLI work. Existing catalogue owners, PR #121 and the research programme retain their scope.

- The offline CLI contact is `fyoz` (OpenAI, Codex session `01a2bd93-19dc-7a70-bf34-79c7f973e623`) on `codex/solidworks-interchange-01a2bd93`. [PR #940](https://github.com/TryUniCAD/Kit/pull/940) opened at [69093ea662](https://github.com/TryUniCAD/Kit/commit/69093ea662cdded7af61e593fd97884b4def527e) against `34b14ab2740bfb1e35557bac8d3d11f367a30e43`. PR assignment to `fyoz` was verified. CI and review are checking the delivery.
- On the opening revision, the [conversion contract preflight](https://github.com/TryUniCAD/Kit/actions/runs/52344261612/job/161895283756) and [collection](https://github.com/TryUniCAD/Kit/actions/runs/52344261612/job/161895283741) passed. [Python steering](https://github.com/TryUniCAD/Kit/actions/runs/52344261725/job/161895192511) required splitting the edit test. The next revision separates source preparation and retains all assertions. The native compatibility suite is a candidate gate.
- [Revision 74708b418b](https://github.com/TryUniCAD/Kit/commit/74708b418ba85f71cebe0ee3bef00731add7a278) passed [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52347364964/job/161905851233) and [scoped review](https://github.com/TryUniCAD/Kit/pull/940#pullrequestreview-6533956485). Source inspection then found ambiguous JSON records and missing Windows process selection. Follow-up verification covers complete wire preservation, receipt ambiguity and both CLI legs through the existing Windows platform roster. Remote source audit, merge-group execution and native acceptance are distinct.
- The work depends on the [cold readback guard](../Changes/Commands/Parts/SolidworksColdReadParity.md), the existing measured writer and exact source and destination receipts. It needs no new schedule, native host or controller lease.
- The exit requires process evidence for strict part import, archive-free JSON, independent reconstruction after source removal, exact measured output and refusal without destination changes. Capture, decoding, semantics, writing and native acceptance across the catalogue remain open.
- [Project synchronization](https://github.com/orgs/TryUniCAD/projects/1) is blocked on the missing `project` permission. No remote project update succeeded. Live claim verification, Status, Assignees, Agent, Runner, branch, delivery and evidence updates and readback are pending. No existing catalogue scope or native resource is claimed.

## B10-GeneratedPartJson

Stephen316 owns this task on `codex/prove-parametric-conversion`, stacked on `codex/solidworks-part-writer-2` ([PR #975](https://github.com/TryUniCAD/Kit/pull/975)).
Delivery: [PR #976](https://github.com/TryUniCAD/Kit/pull/976).
Scope: SLDPRT to Kit JSON and back for the part families that Kit generates. It extends [B10-MeasuredPartJson](#b10-measuredpartjson) to more families and to all their driving dimensions.
Dependencies: B10-MeasuredPartJson for the route and A12d-SharedPartFeatures for the writers.
No native resource is claimed. All checks are offline.
Done: 28 parts in seven families are rebuilt from JSON alone with identical bytes. Each driving dimension was edited and read back. One edit is equal to a measured part. The ordinary reader returns both bodies of the generated cut parts. See the [change entry](../Changes/Commands/Parts/SolidworksPartConversion.md) and the [record](../../re/solidworks/records/PartConversion2026.md).
Exit: each family has a native measurement of a part that was edited in JSON, and unsupported input is refused.
Open: the native measurement of 17 pending parts and of all other edited sizes. The catalogue qualification does not change.
The live project item is not updated. This record is the only claim.

## B11-FirstUseGuides: installation and recovery guidance

Codex documentation worker owns `feat/b11-documentation-usability-20261127`.
Scope: installation, first use, format selection and result recovery guidance.
Dependencies: current public metadata/API and the B10 CLI contract.
Delivery: [PR #377](https://github.com/TryUniCAD/Kit/pull/377).
See the [first-use change entry](https://github.com/TryUniCAD/Kit/blob/8c2a2affc/Documentation/Changes/Guides/FirstUseWorkflow.md) on that delivery branch.
Exit: source-backed corrections, link/render evidence where available, current-head CI and configured approval.
Representative-user evaluation and the broader B11 exit remain open.

## A08h-FusionUnequalAxis20261127 research evidence

Codex owns a bounded unequal two-sided Fusion revolution campaign on `feat/fusion-unequal-revolve-20261127`.
The [owning child](../Reference/Research/AutomationSteps.md#a08h-fusionunequalaxis20261127) records dependencies, evidence and exit requirements.
The [package](../../re/Fusion/UnequalAxis20261127/README.md) retains native source controls, explicit refusals and deterministic reader receipts.
Publication uses [PR #393](https://github.com/TryUniCAD/Kit/pull/393); B02–B05 and the production snapshot remain unchanged.
Planning-register linkage follows stable availability of that separate work.

## A16-DecodedReadWrite20261127

Codex owns the user-requested full decoded SOLIDWORKS/Fusion SDK and CLI read/write implementation on `feat/decoded-cad-read-write-20261127`.
Delivery is [PR #397](https://github.com/TryUniCAD/Kit/pull/397). The [owning register](../Reference/Research/AutomationSteps.md#a16-decodedreadwrite20261127) records eight decided active child scopes, dependencies and explicit exit conditions.
The [change entry](../Changes/Research/Encoder/Promotion/Decoded/DecodedFeatureWriterPromotion.md) links the per-family inventories, new generative prototypes, retained refusals and remaining acceptance gaps.
Existing separate PR ownership is preserved; this work does not establish broad native writer or conversion acceptance.
Native verification is waiting for the tailnet CAD API, which timed out before any job dispatch.
Offline production work adds reversed cold-part SDK/CLI reading and generative candidate preparation with the exact native publication gate retained.
The Fusion independent-side geometry child remains separate from complete strict source projection and native writer acceptance.
Its subsequent reader child adds strict read-only source projection through the SDK and CLI after complete live and saved-state checks.
The principal XZ extension reads all 68 committed draft sources through pinned SDK/CLI `6087ed24c`, with qualification gaps retained.
The measured cold-part CLI parity child reaches the existing SDK writer contract without changing its complete regenerated-document comparison or exact native receipt gate.
The rim-fillet reader child adds bounded strict SDK/CLI projection of all 22 measured circular sources, with selected rim, parameter/mode bindings and full prior/current/snapshot validation. Its source output remains read-only; current production/native acceptance and full decoded-feature writing remain unfinished.
Full decoded-feature writing remains active implementation work, with native acceptance unavailable while the API is down.

## Catalogue recipe mode classification

Task `A08c-RecipeModeStatus` is active under the [automation register](../Reference/Research/AutomationSteps.md).
Codex owns `codex/catalogue-semantic-clusters`; delivery is [PR #491](https://github.com/TryUniCAD/Kit/pull/491).
Dependencies are the existing recipe specifications, builder registry, mode guards and sealed catalogue evidence.
The bounded reporting repair preserves all 62 sample identities and canonical cases.
It distinguishes seven reserved entries using six existing recipe families from 568 entries without an executable route.
The [change entry](../Changes/Research/Supervisor/Catalogue/Planning/ReservedRecipeModes.md) retains classification and process evidence.
Exit requires planner/controller process checks and current-head CI and review. Native builders and full semantic qualification remain unfinished.

## Bounded native fillet authoring

Task `A08c-FilletConstant` is active, owned by Codex on `codex/catalogue-fillet-builder`.
Its delivery is [PR #492](https://github.com/TryUniCAD/Kit/pull/492). Dependencies are written fillet/block recipes,
extrude authoring, semantic topology selection and the exclusive native oracle.
The [scope and evidence](../../re/automation/Acceptance/CatalogueFillet/README.md)
record the compiler/process pass and composed-source four-case native audit
(20 archives, 48 witnesses, eight planned force stops and zero graceful exits). Discovery admission, decoder semantics and production acceptance remain open.

## Bounded angle-distance chamfer authoring

Task `A08c-ChamferAngleDistance` is active, owned by Codex on `codex/catalogue-chamfer-builder`.
Its separate delivery PR is pending, stacked on ready PR #492's selector/seed.
The [scope, dependencies and evidence](../../re/automation/Acceptance/CatalogueChamfer/README.md)
record the written 45-degree distance-only contract and 94-check process pass.
Native measurement, discovery admission and all product CAD acceptance remain open.
PR #240's cold SDK equal-/two-distance modes retain separate ownership.

Delivery update: `A08c-ChamferAngleDistance` is owned by Codex in [draft PR #495](https://github.com/TryUniCAD/Kit/pull/495), stacked on PR #492. The actual compiler/refusal/planner/selector boundary passed 94 checks; exclusive native author/save/edit/restore/reopen/readback remains pending, so qualification-only routing and the provisional domain remain unchanged.

Evidence update: `A08c-ChamferAngleDistance`, owned by Codex in PR #495, now retains exact-source0309 research desktop proof for 4 native-verified cases, 16 archives and 40 typed witnesses; all 4 decodes remain unresolved. All 8 exits were planned owned force stops, with no graceful exits. Discovery/portable/product acceptance remains open; current-head CI and configured review are still required. [Native evidence](../../re/automation/Acceptance/CatalogueChamfer/NativeEvidence.md).

Task claim: `A08c-SimpleHole`, owned by Codex on `codex/catalogue-simple-hole-builder`, implements the missing qualification-only typed simple-hole catalogue builder in [draft PR #498](https://github.com/TryUniCAD/Kit/pull/498), based on PR #495. Dependencies: written hole-simple, generated block/unique top-face selector, driving hole placement, pinned interop, exclusive native owner. Exit requires real compiler/refusal/compatibility and author/save/edit/restore/reopen receipts plus current CI/configured approval. The 118-degree drill-point variation, discovery and product CAD acceptance remain unfinished.

Repair update: `A08c-SimpleHole`/PR #498 remains active. Original source823 stays native_verified0/all4 rejected. The strict profile/type/explicit-body-scope repair has113 passing process checks plus a separate integer-count refusal proof. Fresh composed ed830 qualifies four bounded native cases/20 archives/48 witnesses; independent audit has zero findings and259 source pins. All20 decoder outcomes remain unresolved, eight accepted owners used planned forced exits (zero graceful), and two failed readback attempts are retained. Current-head CI/configured approval, discovery, unsupported hole variants and portable/product acceptance remain open. [Source-bound evidence](../../re/automation/Acceptance/CatalogueSimpleHole/NativeEvidence.md).

Task claim: `A08c-InwardShell`, owner Codex on `codex/catalogue-inward-shell-builder`, adds a separate qualification-only written shell catalogue builder based on PR #498 `4ce3123081e39790a0d4ac098aeb236d9d4b3d4f`. Delivery is [draft PR #506](https://github.com/TryUniCAD/Kit/pull/506). Dependencies: generated SeedBody40×20×10, unique semantic top face, typed inward IShellFeatureData, licensed pinned interop, shared research pipeline and exclusive native owner. Proposed thickness0.5–3mm remains provisional; outward and multiple-thickness variants are explicitly unsupported. Exit requires real compiler/selector/refusal/planner compatibility and controlled author/save/edit/restore/fresh-reopen readback plus current CI/configured approval. PR #250/#255/#262 retain separate source/SDK ownership and undisclosed sealed cases are untouched. Discovery, broad shell domains, portable/product and queue acceptance remain open.

## A08c-ScaleBody

Owner: Stephen316 / Codex `/root/resume_native/diagnose_cf3_native`, runner OpenAI, 2026-12-05.
Status: checking. Measured source8e verified four native scale controls; all four decodes remain unresolved. Draft PR512 is published. Current-head CI, configured actual approval and project synchronization remain pending.
Scope: qualification-only uniform origin scale of generated 40 x 20 x 10 mm SeedBody. Four factor controls are 1.25, 2, 2.375 inch and 3, with independent edits, restoration and fresh owner reopen. Nonuniform scaling and other origins remain unsupported.
Dependencies: published PR509 at `4acbf49b88947667327976f9784ec179d3464f54`, existing typed block/recipe/native-comparison code, and the parent-owned licensed oracle. No new unimplemented task prerequisite is inferred beyond the supplied base. Delivery ancestry and external-resource requirements remain explicit in the full task record.
Delivery: branch `codex/catalogue-scale-body-delivery`, [draft PR512](https://github.com/TryUniCAD/Kit/pull/512). The frozen original967 rejection and native8e producer remain immutable. No earlier blocked shell publication was retried.
Exit: revision-bound native creation/scope/factor edits/restoration/fresh saved reopen with healthy controls, process refusal/compatibility evidence, current delivery CI and configured actual approval. Merge-group acceptance and portable conversion remain separate.
Evidence: native8e verified 4 controls, 15 archives, 38 measurements and 273 pins; 8 planned forced owners, 0 graceful, 9 total exited. Raw selection0/[] remains intact, with independent actual rollback identity. Original967 still has 0 native verifications. Narrow delivery process selection passed 11 checks in 63.80 seconds; no new native qualification of that delivery revision is claimed.

[Owning register](../Reference/Research/AutomationSteps.md#a08c-scalebody) and [native evidence](../../re/automation/Acceptance/CatalogueScaleBody/NativeEvidence.md).

## Catalogue builder integration delivery

Task `A08c-CatalogueIntegration`, owned by Codex in [draft PR #530](https://github.com/TryUniCAD/Kit/pull/530) on `codex/catalogue-builder-integration`, combines PRs #495, #498, #506, #509, #512, #517, #520 and #521.
The [owning register](../Reference/Research/AutomationSteps.md#a08c-catalogueintegration) retains scope, dependencies and exit conditions.
The [change entry](../Changes/Research/Builders/CatalogueBuilderIntegration.md) maps the exact source heads and preserved limitations.
Status remains checking until current integration CI, actual configured approval and native merge-group acceptance pass.
Original PRs are closed unmerged as superseded; historical native receipts do not qualify the integrated revision.
The production support snapshot and roadmap milestones remain unchanged.

The eight original catalogue PRs were closed unmerged after verified inclusion in PR #530; their source branches remain retained.
The integration remains checking, with current-head C# source repairs and fresh CI/review pending.

## Native build failure diagnostics

Task `A08c-SolidWorksPrimaryFailure` is active under the [automation register](../Reference/Research/AutomationSteps.md).
Codex owns [PR #489](https://github.com/TryUniCAD/Kit/pull/489) on `codex/catalogue-primary-failure`, depending on PR #478's configured failure recorder.
Scope is original build/units exceptions and separate document-cleanup diagnostics.
Exit requires compiler/process evidence, receipt inspection, current-head CI and configured review.
Owner-controlled native reproduction remains pending while the separate continuous programme owns the oracle.
The [change entry](../Changes/Research/Encoder/Desktop/SolidWorksBuildFailurePreservation.md) preserves the evidence and limits.
B02, B03, B05 and the production support boundary remain unchanged.

PR #530 integrates lifecycle main `679457827236f2ed79ebfb46614cc16e20149c8f` with both source histories and all original evidence retained.
The [owning register](../Reference/Research/AutomationSteps.md#a08c-catalogueintegration) records process proof and current delivery gates.

### B04-SW2026-SKETCH-PROPS

Status is checking. Stephen316 / Codex owns this property reader child on
`codex/solidworks-empty-sketch-properties`, project item
`PVTI_lADOFJcHKs4BtfoKzhSCobs` (In Progress), delivery [PR #619](https://github.com/TryUniCAD/Kit/pull/619).
Depends on [PR #612](https://github.com/TryUniCAD/Kit/pull/612) and the
sealed native P02 and P03 cases. Exit requires proven owner admission and
refusal controls, preserved model evidence, CI and configured review.
[Change and evidence](../Changes/Solidworks/Inspection/Properties/SolidworksSketchOnlyPropertyOwners.md).

### A08c-CutEmptyProps

Status is checking. Stephen316 / Codex owns the empty property scope for
centered cuts on `codex/cut-equation-empty-props`, project item
`PVTI_lADOFJcHKs4BtfoKzhSDs-o` verified In Progress. Delivery [PR #626](https://github.com/TryUniCAD/Kit/pull/626).
Depends on [PR #619](https://github.com/TryUniCAD/Kit/pull/619) and the typed
P04 reader. No live CAD host is claimed. Exit requires verified empty owners,
refusal of changed streams, preserved geometry, CI and configured approval.
[Evidence](../Changes/Solidworks/Inspection/Properties/SolidworksCutEquationOwners.md).
