# Conversion completion backlog

The original `A08c-SolidWorksFailureDiagnostics` delivery closed without merge in [PR #478](https://github.com/TryUniCAD/Kit/pull/478).
The [automation register](../Reference/Research/AutomationSteps.md#status-and-ownership) owns its configured capture diagnostic scope and remaining native evidence.
The production conversion boundary is unchanged.

`A08c-SolidWorksOpenRetry` is checking in the [automation register](../Reference/Research/AutomationSteps.md#status-and-ownership).
It adds bounded native startup recovery and stage measurements to the continuous capture dependency in PR #288.

## Fusion reader delivery

On 2026-12-28, main `7034e58a55` included [source decoding](https://github.com/TryUniCAD/Kit/pull/476), [capture recovery](https://github.com/TryUniCAD/Kit/pull/477) and [measured SOLIDWORKS part interchange](https://github.com/TryUniCAD/Kit/pull/940).
The [edit and restore checks](https://github.com/TryUniCAD/Kit/pull/941) are a separate delivery.
The following deliveries belong to `jdharcourt`. [PR #516](https://github.com/TryUniCAD/Kit/pull/516) closed without merging. Its reviewer changes are outside this stack.

| PR                                                | Base | Scope and remaining work                                                                                            | Offline verification revision                             |
| ------------------------------------------------- | ---- | ------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| [#508](https://github.com/TryUniCAD/Kit/pull/508) | main | Merged at `2d869bc6f9` with body tracking and 19 restored form records. Independent controls remain open.           | `81e1a7b79a` · 118 cases and four deterministic replays   |
| [#510](https://github.com/TryUniCAD/Kit/pull/510) | main | Merged at `ee8f304e29` with #513 and the top-face offset. Two trailing ACT bytes remain unexplained.                | `b40d6152a8` · 42 cases                                   |
| [#513](https://github.com/TryUniCAD/Kit/pull/513) | #510 | Merged into #510 at `a3f1cbf674`. Read a flat-bottom blind hole. Preserve refusal of both unexplained edited saves. | `32732f08e9` · 82 cases                                   |
| [#515](https://github.com/TryUniCAD/Kit/pull/515) | main | Read a separate mirrored body about the YZ plane. Verify the edited save and unused controls.                       | `f56f47aeb3` · 164 cases including registry compatibility |

The suites overlap. The [first #508 candidate](https://github.com/TryUniCAD/Kit/actions/runs/52356846848) exposed five changed Fusion fingerprints. The [repair](../Gotchas/Research/Readers/State/DesignTrackingLeaksIntoAuxiliaryProfiles.md) scopes tracking to design profiles. The repair passed 16 cases at `c1a938294b`. The [offset and hole census](../Changes/Ci/Testing/Refusals/OffsetHoleDiagnostics.md) preserved all 714 read modes at `fe4d23de4f`. A further 172 archive, SDK and CLI cases passed. The [mirror census](../Changes/Ci/Testing/Refusals/MirrorSchemaDiagnostics.md) preserved all 714 read modes at `f0dae433ab`. The combined stack passed 219 archive, SDK, CLI and registry cases. Each revision reproduced all 19 planning views against the unchanged main generator.
The [campaign register](../../re/CadCampaign20261205/Register.json) retains the prior evidence and unfinished exits. The project records the offset and hole tasks in Verification. The [mirror project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=330082780) records the handoff and outstanding controls.
These checks cover offline reading only. Native edits, writing and bidirectional acceptance remain open. Check each PR for current CI and review.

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

The historical baseline is main `e04e7b78699d3f567409937007b00b567620078a`, inspected on 2026-11-15.
The November inventory below preserves its original observations. Use the [current Fusion delivery](#fusion-reader-delivery) and refresh live PRs before claiming work.
PR head links pin the observations. They do not establish current review or CI readiness.
Refresh the inventory before claiming work.

[PR #94's step register](https://github.com/Stephen316/Kit/blob/25d9104cebfa2106e0f950cc01c49b9b61d0c879/Documentation/Reference/Research/AutomationSteps.md)
records the original A01–A16 claims. Use the [current register](../Reference/Research/AutomationSteps.md) after the merge of PR #158.
Its [plan](https://github.com/Stephen316/Kit/blob/25d9104cebfa2106e0f950cc01c49b9b61d0c879/Documentation/Reference/Research/AutomationPlan.md)
keeps programme implementation on that PR, including later feature and format expansion.
The broad plan does not mean that every later gap is actively being implemented.
Record child claims in the current register before starting overlapping work.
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

| ID  | Deliverable                                            | Status   | Owner and delivery                                            | Depends on                                   | Exit condition                                                                                                                                        |
| --- | ------------------------------------------------------ | -------- | ------------------------------------------------------------- | -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| B01 | Supported version, feature and route matrix            | Complete | jdharcourt, [#968](https://github.com/TryUniCAD/Kit/pull/968) | Current source and PR inventory              | Every intended family has explicit file types, vendor versions, feature scope and directional routes, with evidence or named gaps.                    |
| B02 | Independent paired semantic qualification              | Blocked  | PR #94 register: A02d, A04c, A05c                             | Licensed native readback and source evidence | Initial paired sketches, bosses and cuts have independent inventories, resolved bindings and measured controls.                                       |
| B03 | Graph comparison and proven format rules               | Blocked  | PR #94 register: A06, A07, A09                                | B02                                          | Ambiguities, field rules and counterexamples are traceable. Qualified comparisons and held-out codecs pass remote gates.                              |
| B04 | Portable neutral-to-native writers                     | Blocked  | PR #94 register: A11, A12; coordinate PR #121                 | B03 and independently understood grammar     | Both writers derive every byte and required relationship from portable semantics, without donor blocks or a CAD runtime.                              |
| B05 | First bidirectional editable conversion                | Planned  | PR #94 register: A13                                          | B02–B04 and application workers              | Both initial directions pass public SDK, preservation, independent edits, restore, rebuild, save and fresh-process reopen.                            |
| B06 | Ordinary part histories and schema coverage            | Planned  | PR #94 register: A16; child owners unassigned                 | B05 and feature-specific evidence            | Qualified sketches, constraints, expressions, cuts, revolutions, finishing operations, patterns and geometry pass held-out route acceptance.          |
| B07 | Complete assembly, configuration and drawing semantics | Planned  | PR #94 register: A16; coordinate drawing PRs                  | B06 and independent native controls          | Supported documents preserve all occurrences, mates, variants, dependencies, drawing dimensions and links through edit/rebuild and reopen.            |
| B08 | Integrate existing native-format and evidence work     | Active   | Each existing PR below owns its scoped delivery               | Each PR's implementation and gates           | Accepted implementations are integrated without reviving donor writers. Their exact capability limits enter B01 and B12.                              |
| B09 | Remaining CAD family adapters                          | Planned  | PR #94 register: A16 child claims                             | B01, B05 and family-specific grammar         | All nine roadmap families have qualified native reads and independent writes for their declared version scope.                                        |
| B10 | CLI workflow and error usability                       | Blocked  | Per-task owners below. User evaluation open.                  | Existing CLI and documented supported cases  | Representative users install, select formats, convert, inspect results and recover from refusal without undocumented assistance.                      |
| B11 | Documentation accuracy, accessibility and evaluation   | Blocked  | jdharcourt for first use and guide evaluation                 | Current public contracts                     | Task guides match source and support limits. Rendered/narrow-view and representative-user findings are resolved or recorded explicitly.               |
| B12 | Directional conversion acceptance matrix               | Planned  | Unassigned release owner; reuse PR #94's A13 evidence         | B01 and each supported route                 | Every promised direction/version passes all CAD criteria on independent cases. Unsupported combinations refuse before output mutation.                |
| B13 | Unattended research and operating evidence             | Planned  | PR #94 register: A15                                          | A07, A08b and A14; A10 only when enabled     | The two-week pilot records recovery, parked jobs, interventions and independently accepted documents unlocked.                                        |
| B14 | Release, runtime and security qualification            | Planned  | Unassigned release owner; separate scoped PRs                 | Qualified release subset, B10–B12            | Clean supported installations, runtime isolation, bounded inputs, destination safety, required security gates and reproducible release evidence pass. |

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

### B08-HoleSolids

Status is checking. [Task 365964394](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365964394) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-hole-solids-01a2d14d`. [PR #1034](https://github.com/TryUniCAD/Kit/pull/1034) opened at `77717fdc42d0bbee18c594e5cb82877de03fefaa` ([delivery 365969621](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365969621)). Work on 2027-01-02 depends on [#1017](https://github.com/TryUniCAD/Kit/pull/1017) at `75c08242753fa23778b82b1a56ee2128aa34e6f1` for development and its acceptance for integration.
Given explicit rectangular seed and upper-face hole inputs, build a neutral design with owned dimensions and reconstruct a closed blind or through solid. Compare topology, mass, centroid and edited dimensions with documented measurements and additional authored designs. Exclude native identity inference, saved data extraction, publication and native measurements.
Use only the disclosed [simple-hole witness dimensions and formula](https://github.com/TryUniCAD/Kit/blob/4ce3123081e39790a0d4ac098aeb236d9d4b3d4f/re/automation/Acceptance/CatalogueSimpleHole/NativeEvidence.md) from [#498](https://github.com/TryUniCAD/Kit/pull/498). Keep the saved-source ownership in #923 and #925, the original catalogue window and all native controller work separate. No saved records, reserved data or native resource.

[Simple hole evidence](../Changes/Commands/Parts/SolidworksSimpleHoleSolids.md#evidence) records both views. Windows SDK ad8e6072f26a36e0fcc70e7439476c9ce3f2e16d produced design-only and full JSON for 15 explicit simple-hole designs. All 30 pairs matched byte for byte across Python 3.13.0 and 3.14.6. Eleven designs matched 48 published witnesses from four #498 research cases at ed83013c87bf275976ed322ebdebd0b246dad37e within 2.73e-12 mm³ volume and 3.56e-15 mm per centroid coordinate. Four further designs have offline geometry only. After moving the adapter calls behind the qualified API boundary, 071e956fbb2c40ff1ae9ed317457ed555b69927e reproduced all 60 simple hole JSON files with unchanged hashes on both runtimes. Shared candidate execution is pending. No new SOLIDWORKS session, native file read, publication or catalogue qualification.
On 2027-01-02, integrate [#1017](https://github.com/TryUniCAD/Kit/commit/4fc113db68dd0a9d36f7efb5f5e69c42fae1a5f2). Keep upper-face hole evidence separate from joined axis and blind pocket coverage. Earlier Windows observations apply to the original revision only. Native acceptance remains open.
On 2027-01-02, integrate [#1017](https://github.com/TryUniCAD/Kit/commit/3fa5ee9e66b72288d7c176db2d3f811bf711b14c). Keep hole design reconstruction separate while integrating the updated pocket reader proof. Prior offline receipts retain their original revisions. No native qualification.

### B08-PocketSolids

Status is checking. [Task 365767818](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365767818) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-pocket-solids-01a2d14d`. [PR #1017](https://github.com/TryUniCAD/Kit/pull/1017) opened at `f490fa6ed542f927c486ecd57e01fe71826509f5` ([delivery 365779143](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365779143)). Work on 2027-01-02 builds on [#1016](https://github.com/TryUniCAD/Kit/pull/1016) at `6fe04093ceb1618c727bff20337f5ae260a996e1`.
Read the two profiles and both depth owners. Prove the complete generated stream set, build the lower-face circular pocket with its analytic floor and check the remaining solid and measures. Require strict refusals and shared candidate checks. No generic boolean or native acceptance.
Use the [shared pocket archive rules](../Changes/Solidworks/Construction/SharedBlindPockets.md) and their disclosed designs. No reserved data or native resource. The campaign, original source selection and measured publication remain separate.
[Windows SDK evidence](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedPocketSolids.md#evidence) at `d7d403652906601d466349571b20e3cfb14ff4ce` covers twelve generated parts and 24 JSON readbacks across both modes. Volumes and areas matched calculated values. Native verification remains open.
On 2027-01-02, integrate [#1016](https://github.com/TryUniCAD/Kit/commit/6569e7b0c95f377438820e084ac4937eca2aedef). Retain the joined stock evidence alongside blind circular pocket geometry. Require strict design verification with BREP excluded even when the caller sets the raw extraction option. Earlier readbacks apply only to their recorded revision. Native acceptance remains open. On [review](https://github.com/TryUniCAD/Kit/pull/1017#discussion_r5122996196), align the internal binder with the dispatch rule so excluding BREP always preserves pocket verification.

### B08-SharedPocket

Status is checking. [Task 365754606](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365754606) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-shared-pocket-01a2d14d`. [PR #1016](https://github.com/TryUniCAD/Kit/pull/1016) opened at `1a84a1c2895260e5c45c240c5b890096f45b2989` ([delivery 365765783](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365765783)). Work on 2027-01-02 builds on [#1015](https://github.com/TryUniCAD/Kit/pull/1015) at `b39496ede2e31e2ceac539919f725f363f7d4bef`.
Construct a rectangular boss and interior blind circular cut with separate depths on the Front Plane. Support radius, diameter and free circles, refuse invalid or unowned cuts, verify typed results on the disclosed designs and pass shared checks. No native qualification.
Use the disclosed [B04-SW2026-CUT research](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/SdkBlindPocket2026.md) for shared construction only. No sealed sources or native resource. The existing campaign, original source selection and measured publication remain separate.
[Offline evidence](../Changes/Solidworks/Construction/SharedBlindPockets.md#evidence) at `34d31ed7f0a9042d993e313fd91fc7ca07e815aa` covers twelve Windows SDK archives, three designs and six depth comparisons across two compression modes. Geometry and native verification remain open.
On 2027-01-02, integrate [#1015](https://github.com/TryUniCAD/Kit/commit/c55eb482a83ff6fc466cb0cb1492c60689402bf4). Keep the joined stock evidence alongside single-stock blind pocket preparation. Shared cases still require both clearance checks and both encodings. Earlier Windows results apply to the recorded revision only. Native acceptance remains open.

### B08-CapsuleDepth

Status is checking. [Task 365667014](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365667014) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-capsule-edits-01a2d14d`. [PR #1015](https://github.com/TryUniCAD/Kit/pull/1015) opened at `93d1a0866e2b132d0e0e48a47cd75118ae5083b2` ([delivery 365673359](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365673359)). [Capsule depth edits](../Changes/Commands/Parts/SolidworksCapsuleDepth.md#evidence) at `324ac083a066f558ab3b2827245950e53b4542a9` restored all 64 projected designs and 32 original solids on the Windows SDK. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1014](https://github.com/TryUniCAD/Kit/pull/1014) at `9ebee052ce88bf2fb2feef204984085842bd60ec`.
Change D1 in millimetres, verify the regenerated original and the edited design, preview the analytic solid, restore the original JSON and refuse stale projections. Require shared candidate checks and review. No native writing.
Use only the [generated capsules](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedCapsuleSolids.md). No exclusive CAD resource requested. Original save semantics, reserved inputs, driving sketch constraints and native qualification remain separate.
Construct the preview boundary from the verified six metre pairs. Keep the validation in the native coordinate scale and exercise exact undo in both read and compression modes.
On 2027-01-02, integrate [#1014](https://github.com/TryUniCAD/Kit/pull/1014) at `0c15e79083fcd3ccb8ac6e920eb38ccf1d8bef25`. Use the verified points in metres to derive the public boundary once. Keep the four joins and two centres unchanged for a depth change and its reversal.
On 2027-01-02, integrate [#1014](https://github.com/TryUniCAD/Kit/commit/73cbaeae2cfb34a7c821c31f977618d34fa89431). Verify displayed joins against the six native pairs and check tangency in metres, including a translated straight length of 2⁻²⁵ m and undo with each encoder and read mode. Keep the depth floor and both regeneration comparisons. Prior exports do not cover the new precision boundary. Native acceptance remains open.

### B08-CapsuleRead

Status is checking. [Task 365651801](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365651801) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-capsule-read-01a2d14d`. [PR #1014](https://github.com/TryUniCAD/Kit/pull/1014) opened at `8a9ccb93837dac68126311e4d831f842066e998d` ([delivery 365663837](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365663837)). [Capsule solids](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedCapsuleSolids.md#evidence) at `2b6d14c7b8f509e2a4112332b1d8f62bdf431970` recovered and measured 32 generated solids on the Windows SDK. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1013](https://github.com/TryUniCAD/Kit/pull/1013) at `6dd3232bdff32ad4a0bb73586ba2c663553db36a`.
Prove all ordered streams from typed input, read generated capsules in design and geometry modes, calculate six-face solids and compare analytic measures. Require strict refusals and shared candidate checks. No generic mixed loop or native acceptance.
Use the [shared capsule rules](../Changes/Solidworks/Construction/SharedCapsuleBosses.md) and their disclosed inputs. No reserved data or native resource. Existing author assignments, native lifecycle and production publication remain separate.
Use the same arc reconstruction as preparation and verify design-only reads against the complete archive. Exercise three short translated centre lines in both read modes.
On 2027-01-02, integrate [#1013](https://github.com/TryUniCAD/Kit/pull/1013) at `8cbfb3a02b5bec868832ffbd24bd2421e055ab0a`. Verify the common point reconstruction in both strict projections, including short translated centres. Do not treat a surplus partition as evidence for a design-only projection.
On 2027-01-02, integrate [#1013](https://github.com/TryUniCAD/Kit/pull/1013) at `4e3e1c1a5d45c6e51203b8cabe0f5e5de07e5075`. Retain the complete stream checks, shared arc reconstruction and corrected integration identifiers.
On 2027-01-02, integrate [#1013](https://github.com/TryUniCAD/Kit/commit/6593e1dac06c1d6eda1b9ed79603f8d9d9a7fd44). Retain the typed support on generated mixed profiles without changing the saved curve fallback. Require strict design proof with either raw flag when BREP is disabled. Prior Windows results remain revision specific. Native acceptance remains open.

### B08-CapsuleBoss

Status is checking. [Task 365633451](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365633451) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-capsule-boss-01a2d14d`. [PR #1013](https://github.com/TryUniCAD/Kit/pull/1013) opened at `78ddbafcb052308c0cdd5770a40be522042dfbc3` ([delivery 365648835](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365648835)). [Capsule preparation](../Changes/Solidworks/Construction/SharedCapsuleBosses.md#evidence) at `c1fee3d8c4f1476529274a60eab950c6dab86229` retained the six points and D1 in all 32 Windows SDK archives. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1011](https://github.com/TryUniCAD/Kit/pull/1011) at `8171d33bd53c86af3f4230e17189f61db1f44837`.
Build a closed two-line and two-arc sketch with shared endpoints and a blind depth from neutral design, refuse inconsistent graphs, verify against disclosed evidence and pass shared checks. No generic slot or native acceptance.
Use only the [disclosed capsule rules](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/CapsuleExtrusionSynthesis2026.md) and shared writer. No held-out payloads or CAD resource. Existing owner assignments, native lifecycle and production publication remain separate.
Reconstruct the two arc intervals from the six stored points before emission. Choose direction from the longer span so a short translated centre line can retain its original tangent joins.
On 2027-01-02, integrate [#1011](https://github.com/TryUniCAD/Kit/pull/1011) at `c57ac7575b54cf69e3a02791805df9997da8c67e`. Check the authored and reconstructed tangent intervals in metres on the integrated part path. Keep the two arcs and four joins independently addressable.
On 2027-01-02, integrate [#1011](https://github.com/TryUniCAD/Kit/pull/1011) at `e2e63c83d3da071f6dcbf1e6a6f8fcc58bbc853c`. Use the revised shared integration case names without changing the reconstructed profile or geometry.
On 2027-01-02, integrate [#1011](https://github.com/TryUniCAD/Kit/commit/53027b43b0567f74d7403657c1fa9b5e030bdad3). Retain the joined axis and cut evidence and the four shared joins of a mixed capsule. Prior Windows observations are specific to their recorded revision. Native acceptance remains open.

### B08-OffsetPreview

Status is checking. [Task 365607668](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365607668) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-offset-preview-01a2d14d`. [PR #1011](https://github.com/TryUniCAD/Kit/pull/1011) opened at `a17bf246fdf4c3241bb3521db470fa69982092a6` ([delivery 365621217](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365621217)). [Offset edits](../Changes/Commands/Parts/SolidworksOffsetEdits.md#evidence) at `993d3b03a7973555aef5d553f10056741f40400e` restored the original JSON for 36 edited solids on the Windows SDK. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1010](https://github.com/TryUniCAD/Kit/pull/1010) at `ad2fa41ec41c4b3b389f3f7941600e967c386395`.
Change the plane distance, circle radius, extrusion depth or side, verify the baseline and preview a fresh solid. Require reversible design edits, stale input refusals, shared integration cases, candidate execution and review. No native writing.
Use the generated candidates from [#1009](https://github.com/TryUniCAD/Kit/pull/1009). No exclusive CAD resource requested. Original-save semantics, reserved requests and native qualification remain separate.
On 2027-01-02, integrate [#1010](https://github.com/TryUniCAD/Kit/pull/1010) at `ba4dc4bbb9de9fa4aedd13d8fcf5aa6343a1b72e`. Verify the original offset archive before editing depth, radius or distance. Keep the unrounded millimetre candidate for exact regeneration.
On 2027-01-02, integrate [#1010](https://github.com/TryUniCAD/Kit/pull/1010) at `25d6614d04ca2c101fa04141f583cc6963d7f739`. Carry the corrected integration case names through the preview path. Keep the unrounded dimension and distinct owner checks.
On 2027-01-02, integrate [#1010](https://github.com/TryUniCAD/Kit/commit/8ac39fddb517ea3bef20c29d050133ee024cc7fd). Preserve both signs and the exact native lengths across edits under the revised reader options. Prior Windows results are specific to their recorded revision. Native acceptance remains open.
On 2027-01-02, integrate [#1010](https://github.com/TryUniCAD/Kit/commit/7e7acf2cb3dc7135f1fec51c30a90c665020d14a). Retain the complete stream damage coverage for design-only reads. Earlier archive and edit observations remain revision specific. Native acceptance remains open.

### B08-OffsetSolids

Status is checking. [Task 365594948](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365594948) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-offset-solids-01a2d14d`. [PR #1010](https://github.com/TryUniCAD/Kit/pull/1010) opened at `07653467215d7446a6ff3d38b7d7f5df5cc63a31` ([delivery 365604348](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365604348)). [Offset solids](../Changes/Solidworks/Inspection/Parts/Curves/PrincipalOffsetSolids.md#evidence) at `586ebf7e29e848e0d35d04104d0b534165a9e59e` recovered all 18 generated solids in the Windows SDK. Each editable projection reconstructed the exact digest. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1009](https://github.com/TryUniCAD/Kit/pull/1009) at `1b57df01c1fcf242bee1a1de848423af829e5e86`.
Open generated offset parts in strict SDK geometry and design modes. Recover the signed support, driver and profile, prove every stream and verify cylinder volume, area and centroid. Require refusals on changed data, shared candidate execution and review.
Use the disclosed designs from [#121](https://github.com/TryUniCAD/Kit/pull/121) at `2a5df64b86454ac01518b71bb97e57ca0205ef96`. No exclusive CAD resource requested. Original-save semantics, the two reserved requests and native qualification stay outside this scope.
On 2027-01-02, integrate [#1009](https://github.com/TryUniCAD/Kit/pull/1009) at `616a57c584c151fa30b9352c5de3f0f921658db4`. Check the plane owner and driver independently, then rebuild the signed support and solid geometry. The Windows comparison covers generated archives only.
Check the exact unrounded display during length recovery. Require distinct feature names and a complete set of generated streams during offset readback, including design-only reads.
On 2027-01-02, integrate [#1009](https://github.com/TryUniCAD/Kit/pull/1009) at `1407b06ac028f06900e270b2c3c7a5b62e6a0197`. Reject a substituted cache name and duplicate sketch and boss labels in strict designs. Exercise the exact round trip of a small radial dimension in both encoders.
On 2027-01-02, integrate [#1009](https://github.com/TryUniCAD/Kit/commit/72a5c38f4a41c070de17f1f26c4e4c076960e77a). Reuse the identical unrounded millimetre search from #993 and keep strict design verification when a raw extraction request accompanies disabled BREP. The prior 18 Windows digests remain specific to their recorded revision. Native acceptance remains open.

### B08-SharedOffset

Status is checking. [Task 365576092](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365576092) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-shared-offset-01a2d14d`. [PR #1009](https://github.com/TryUniCAD/Kit/pull/1009) opened at `6d183e86ded8099337886c186bc7c646f0f49b2a` ([delivery 365591531](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365591531)). [Shared offset planes](../Changes/Solidworks/Construction/SharedOffsetPlanes.md#evidence) at `2144cc22496eca2bce3ed2c3e3e9298369b01820` reproduced 18 archive digests across two Windows SDK runs. Native validation and shared candidate execution are pending. Work on 2027-01-01 builds on [#1007](https://github.com/TryUniCAD/Kit/pull/1007) at `c72425d7744b63176739a370eaf96c327fbcd88a`.
Build the linked plane, dimension, profile and forward boss from authored input on Front, reversed Top and Right. Verify generated identifiers, support transforms and independent edits through shared integration cases. No original save decoding or publication.
Use the disclosed source rules and designs from [#121](https://github.com/TryUniCAD/Kit/pull/121) at `2a5df64b86454ac01518b71bb97e57ca0205ef96`. Keep both reserved requests closed. No CAD host reserved. Original-save capture and qualification remain with CadCampaign20261204. This change only prepares independent generated inputs.
On 2027-01-02, integrate [#1007](https://github.com/TryUniCAD/Kit/pull/1007) at `bcd1275bac7c73d58072320dc8e17bcb2769188d`. Keep the plane sign and support ownership distinct from boss direction. The newly generated offset archive hashes have no matching native measurements.
On 2027-01-02, integrate [#1007](https://github.com/TryUniCAD/Kit/pull/1007) at `41386b686a4812319a79f3b12956225920b15cea`. Keep the signed translation and original parent plane independent of the exact destination and body checks on the shared part path.
On 2027-01-02, integrate [#1007](https://github.com/TryUniCAD/Kit/commit/b34183ef7b2c77efce757fe4a177e6c7580f0136). Keep the plane reference, explicit display placement and offset driver paired on the updated principal revolution stack. Retain the prior Windows evidence at the recorded revision. Native acceptance remains open.
On 2027-01-02, integrate [#1007](https://github.com/TryUniCAD/Kit/commit/421c7b8e5dc48217591de0d4cabf611d6538c049). Use the corrected part option handling without changing offset preparation or the authored radial placements. Earlier Windows exports remain revision specific. Native acceptance remains open.

### B08-RevolvePreview

Status is checking. [Task 365564637](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365564637) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-revolve-preview-01a2d14d`. [PR #1007](https://github.com/TryUniCAD/Kit/pull/1007) opened at `1b77cdd5abec95039a6a2f4de64c095b206ccb22` ([delivery 365571137](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365571137)). [Revolution angle edits](../Changes/Commands/Parts/SolidworksRevolveEdits.md#evidence) at `aeab9475fce19215f2136f982428b2c01f96873e` restored each original projection exactly across eight SDK edits. Both edited volumes agreed with existing observations to within 2.1 × 10⁻¹⁶ relative error. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1006](https://github.com/TryUniCAD/Kit/pull/1006) at `ede6aff149438b6cb51b1a15a3a6a119930f9f0d`.
Rebuild the two disclosed principal revolutions after a driving angle edit from validated Kit JSON. Compare with historical edit observations and reject invalid angles and stale source documents in shared CI. No native publication.
Use the two disclosed historical edits from [#244](https://github.com/TryUniCAD/Kit/pull/244) at `f7e5cf5984ea518df7e50d0af8a24d3e721d9bb0`. Do not open the 60 reserved saves. No CAD host reserved. Leave publication, the independent original-reader campaign and the thin and alternate end modes separate.
On 2027-01-02, integrate [#1006](https://github.com/TryUniCAD/Kit/pull/1006) at `0002597bd2845a07cd54065aeff09cdba387e275`. Authenticate the original directed axis and projection before each angular edit. Preserve the two disclosed revolution cases and the existing publication boundary.
On 2027-01-02, integrate [#1006](https://github.com/TryUniCAD/Kit/pull/1006) at `0469c363b7b8b5a1067f1210614a1e8fd24b9da4`. Authenticate the full generated design before an angle edit, including the directed axis and every stream name.
On 2027-01-02, integrate [#1006](https://github.com/TryUniCAD/Kit/commit/bd0e3f3204502caf778c86ec1e556d5ddd235492). Keep the angle preview on the revised design-only reader with the signed datum and exact ordered stream checks. Earlier results apply only to their recorded revisions. Native acceptance remains open.
On 2027-01-02, integrate [#1006](https://github.com/TryUniCAD/Kit/commit/fa632deca3699ed81e0cd8869b524acdf895b46e). Retain the corrected part option handling and both signed directions of the angle preview. The earlier Windows exports remain revision specific. Native acceptance remains open.

### B08-RevolveSolids

Status is checking. [Task 365546332](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365546332) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-revolve-solids-01a2d14d`. [PR #1006](https://github.com/TryUniCAD/Kit/pull/1006) opened at `066f00936a9d0927b64764f67bc45d158f80e29e` ([delivery 365556986](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365556986)). [Principal revolve solids](../Changes/Solidworks/Inspection/Parts/Curves/PrincipalRevolveSolids.md#evidence) at `ddab1289569c4284dde1e4bc470c01f2a0326f94` recovered the actual support, signed axis and six-face body for both encoders. Shared candidate execution is pending. Work on 2027-01-01 builds on [#1004](https://github.com/TryUniCAD/Kit/pull/1004) at `fb4395e3d3ced60a59eec1bba1b27cb7acd019e7`. Integrated its explicit endpoint correction at `dee86089e1a5e3fcc39f7acd42825253126018a4`.
Read the two generated one-sided revolutions from each compression mode, recover the driving angle and selected axis, construct analytic solids only after complete stream regeneration, and reject inconsistent inputs in shared CI. No saved-document or publication claim.
Reuse the exposed field knowledge and measurements from [#244](https://github.com/TryUniCAD/Kit/pull/244) at `f7e5cf5984ea518df7e50d0af8a24d3e721d9bb0`. Do not open the 60 reserved saves. No CAD host reserved. Leave publication, the independent original-reader campaign and [#247](https://github.com/TryUniCAD/Kit/pull/247) and [#248](https://github.com/TryUniCAD/Kit/pull/248) separate.
On 2027-01-02, integrate [#1004](https://github.com/TryUniCAD/Kit/pull/1004) at `00215cd62881cf3c5104ead32416016bb02df038`. Require the complete logical stream comparison before exposing the generated revolution. Both read modes preserve the directed axis and principal support.
Verify stamped revolution designs even when an extra cache name is present. The strict read checks now exercise both the biography and the ghost partition in both modes.
On 2027-01-02, integrate [#1004](https://github.com/TryUniCAD/Kit/pull/1004) at `21be22fc050acaeb002cdd6f1ab25d6444d66961`. Keep the case-sensitive destination guard and require complete ownership in design-only reads, including archives with a surplus partition name.
On 2027-01-02, integrate [#1004](https://github.com/TryUniCAD/Kit/pull/1004) at `d64eb9469a58db71da4f9191cfb75db8310c08d9`. Retain the destination check with its revised integration case rationale and the design-only guard against extra streams.
On 2027-01-02, integrate [#1004](https://github.com/TryUniCAD/Kit/commit/e76ce1ce39376ec44a07b7e3002641d9325eef44). Retain the joined stock reader and shared part validation alongside principal revolution dispatch. Physical payloads retain precedence. Earlier results apply only to their recorded revisions. Native acceptance remains open.
On 2027-01-02, integrate [#1004](https://github.com/TryUniCAD/Kit/commit/c7278144bb58f2e2dffa3eeb7d7d878b86285030). Normalize the raw BREP option before reading a design that excludes BREP. Strict reads must still prove the Right or Top support and reject changes to the archive. Keep the two earlier Windows observations bound to their recorded revisions. Native acceptance remains open.

### B08-SharedRevolve

Status is checking. [Task 365528687](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365528687) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-shared-revolve-01a2d14d`. [PR #1004](https://github.com/TryUniCAD/Kit/pull/1004) opened at `5c720956a11ac2448dc95f60c5cfd54bf7bf4c8d` ([delivery 365542678](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365542678)). [Shared principal revolutions](../Changes/Solidworks/Construction/SharedPrincipalRevolves.md#evidence) at `5c4f3e61c99a3e5c9c7f12500c9afed3eda134f7` matched both classic archive digests and all ten streams with either encoder. Shared candidate execution is pending. Work on 2027-01-01 builds on [#999](https://github.com/TryUniCAD/Kit/pull/999) at `6648f1ddfedf77b290bca1b0716d854add0897bb`.
Construct the two disclosed one-sided revolve designs from neutral inputs using a single field table, verify generated archives against measured digests, reject unsupported shapes, and exercise the shared candidate. No publication or held-out claim.
Use only disclosed construction, requests and receipts from [#244](https://github.com/TryUniCAD/Kit/pull/244) at `f7e5cf5984ea518df7e50d0af8a24d3e721d9bb0`. Keep its publication scope, [#247](https://github.com/TryUniCAD/Kit/pull/247), [#248](https://github.com/TryUniCAD/Kit/pull/248) and the separate original-reader campaign independent. Leave the 60 reserved saves closed.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#999](https://github.com/TryUniCAD/Kit/pull/999) at `24fcdf78d6e0eceda1b2fb07832e87b285072153`. Use only the two disclosed principal-plane revolutions with the shared layout tables. Publication stays with #244 and the reserved cases remain untouched.
Require exact agreement between the destination stem and the authored revolution name before preparing either principal support.
On 2027-01-02, integrate [#999](https://github.com/TryUniCAD/Kit/commit/2d020e3763717b06faad845e370929551937fb26). Retain the two disclosed principal-plane preparations, including the authored self name and explicit three-coordinate placement. Earlier results apply only to their recorded revisions. Native acceptance remains open.
On 2027-01-02, integrate [#999](https://github.com/TryUniCAD/Kit/commit/b5e96b15d19943c5e1975730713bebcd61865a1f). Include the renamed preview suite. [Reviewer compatibility](https://github.com/TryUniCAD/Kit/actions/runs/53304718119/job/165078275844) exhausted the input budget at `e76ce1ce39376ec44a07b7e3002641d9325eef44`. Move the older tail of the task array into the existing supplemental input in the same order. Retain all fields, schedules, limits and checks.

### B08-PartEditGeometry

Status is checking. [Task 365486653](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365486653) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-part-edit-geometry-01a2d14d`. [PR #999](https://github.com/TryUniCAD/Kit/pull/999) opened at `cf9821aee65eb567b1ec5133921549d4406c475a` ([delivery 365492509](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365492509)). [94 dimension previews](../Changes/Commands/Parts/SolidworksPartEditPreviews.md#evidence) matched the planned volumes within 7e-16 relative on Windows at `f1f20475d3ab4b88a226f92382f18df6609d475e`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#998](https://github.com/TryUniCAD/Kit/pull/998) at `3b775e2336a3a42465dc6ed4d82700fdd3436b22`.
Validate the original projection and return only rebuilt geometry and body summaries for independent edits. Exercise generated designs, stale inputs and unchanged publication gates.
Return geometry and body summaries from typed plans after source regeneration. No native resource, new writer or measurement claim.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#998](https://github.com/TryUniCAD/Kit/pull/998) at `90deade9151bbd3912dab766817c749f248718ab`. Preview and publication share the verified source projection. Only publication regenerates the canonical edited archive and requires a matching measurement.
On 2027-01-02, integrate [#998](https://github.com/TryUniCAD/Kit/commit/343af1dbde0e05649dc02552219cf6aad055e1b4). Preserve the editable source projection and the exact geometry comparison across the shell and two-stock reads. Windows preview observations remain limited to their recorded revision. Native acceptance remains open.
[Collection at 2d020e37](https://github.com/TryUniCAD/Kit/actions/runs/53304549987/job/165077756616) found two modules named `ProfileTests.py`. Use `PreviewProfileTests.py` for the SOLIDWORKS preview cases. Both suites retain their original cases and assertions.

### B08-GeneratedShellSolid

Status is checking. [Task 365475496](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365475496) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-shell-solid-01a2d14d`. [PR #998](https://github.com/TryUniCAD/Kit/pull/998) opened at `a969ef149ab15ae527e4a4eff0bbe5a91f86295a` ([delivery 365482054](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365482054)). [Ten shell readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedShellSolid.md#evidence) matched the pending requests on Windows at `e025d1f24a0607a3ed0b8f3ba11f39d7ed27744b`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#997](https://github.com/TryUniCAD/Kit/pull/997) at `1f522880d25e725482a2b423b0ae08b759a4c5fe`.
Compare every generated stream. Keep the two driving dimensions, selected end cap and final body identity. Derive and check the eleven faces, area, volume and centroid. Require JSON replay, archive and measurement refusals, review, CI and merge group execution.
Reuse the single opening rim from [#262](https://github.com/TryUniCAD/Kit/pull/262) with the shared constructor from [#975](https://github.com/TryUniCAD/Kit/pull/975). Keep the original cancelled delivery, source controls, separate [#252](https://github.com/TryUniCAD/Kit/pull/252) writer, [#255](https://github.com/TryUniCAD/Kit/pull/255) saved reader and [#257](https://github.com/TryUniCAD/Kit/pull/257) rollback independent.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#997](https://github.com/TryUniCAD/Kit/pull/997) at `c47a08cbd4bed01c2f5f6a7c0745d95c70e0a4b6`. Derive eleven faces only after every generated stream matches. The reversed-stock refusal remains in place and all ten native shell observations remain pending.
On 2027-01-02, integrate [#997](https://github.com/TryUniCAD/Kit/commit/c8ca56515f4b60f329c3c69d2fb97da2a67d9fd0). Preserve the open shell read boundary and the revised two-stock comparison. The Windows SDK observations remain limited to the recorded revision. Native acceptance remains open.

### B08-PrismSurface

Status is checking. [Task 365466098](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365466098) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-prism-surface-01a2d14d`. [PR #997](https://github.com/TryUniCAD/Kit/pull/997) opened at `652a8d89e55677bfc169323eb1a57d0e27db0c01` ([delivery 365472490](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365472490)). [Nineteen strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksPrismSurfaceArea.md#evidence) reproduced the measured files on Windows at `da6a4edb5b680829a3bc48d5e61ff0c6a1a00d24`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#996](https://github.com/TryUniCAD/Kit/pull/996) at `33699f664d60c71e5896c782e72d56b5f86c1e6d`.
Carry the analytic area and check the volume and extents against the closed planar shell. Keep design-only and saved-body reads separate. Exercise strict read, JSON, typed publication, review, CI and candidate execution.
Keep the active partition authoritative. Compare the eight original and edited generated straight-sided files and keep [#989](https://github.com/TryUniCAD/Kit/pull/989) compression options. Saved prism and native lifecycle work stay separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#996](https://github.com/TryUniCAD/Kit/pull/996) at `7d5feba9443cbf782e25a0af55d25b9567f779a0`. Carry the generated prism area through both the strict solid and the design body. Preserve the existing saved-part and reversed-profile limits.
On 2027-01-02, integrate [#996](https://github.com/TryUniCAD/Kit/commit/0faeaafec457e98c0bd79f5d868d125d6fc85861). Keep the original prism measures linked to the active geometry and preserve the updated two-stock archive comparison. Earlier Windows measurements remain bound to their original revision.

### B08-GeneratedCutSolids

Status is checking. [Task 365454490](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365454490) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-stock-solids-01a2d14d`. [PR #996](https://github.com/TryUniCAD/Kit/pull/996) opened at `b462c2963709d55e63e2d8932b4df07fcef9db0b` ([delivery 365463288](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365463288)). [One strict readback](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedCutSolids.md#evidence) reproduced the measured archive on Windows at `036f4ae2438e74bc21fd81e6826fe84d6bee2400`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#995](https://github.com/TryUniCAD/Kit/pull/995) at `c9c853d621c271e547a77e107974c59316eec548`.
Match every ordered stream from the shared constructor. Keep the two body identities, selection and through-all termination. Check analytic geometry for an enclosed hole and one-side notches. Verify measured typed writes, refusals, CI, review and candidate execution.
Integrate geometric construction from [#249](https://github.com/TryUniCAD/Kit/pull/249) with [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). The original writer and [#476](https://github.com/TryUniCAD/Kit/pull/476) and [#477](https://github.com/TryUniCAD/Kit/pull/477) control campaign remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#995](https://github.com/TryUniCAD/Kit/pull/995) at `22e358de0d3e4b3c29b05e178105743d0d22ab68`. A circular through cut still selects only the first of two stocks. The strict reader requires all streams before it derives the two solids.
On 2027-01-02, integrate [#995](https://github.com/TryUniCAD/Kit/commit/49215b49b5606844dadec1b3eadeb0edc97c572d). Keep the original three-operation limit and full stream comparison for the selected stock. Retain the corrected sweep archive comparison from #995. Existing measurement scope only.

### B08-GeneratedSweepSolid

Status is checking. [Task 365444672](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365444672) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-sweep-solid-01a2d14d`. [PR #995](https://github.com/TryUniCAD/Kit/pull/995) opened at `8cf6e6261e4832fb398fbfb11e3f702ae0411a3d` ([delivery 365452111](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365452111)). [Two strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedSweepSolid.md#evidence) reproduced the measured archives on Windows at `4e21496e3cd04649f68444e72a6516c6f3317965`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#994](https://github.com/TryUniCAD/Kit/pull/994) at `62e6fd3b9136e1e46eae321fc9f28b1f73ad61e9`.
Require exact shared regeneration including ghost wire ownership, strict SDK geometry, shape and density checks, refusal coverage and typed writes. Require scoped approval, CI and merge candidate execution.
Integrate geometric construction from [#238](https://github.com/TryUniCAD/Kit/pull/238) with [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). The original writer and [#245](https://github.com/TryUniCAD/Kit/pull/245) saved-file work remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#994](https://github.com/TryUniCAD/Kit/pull/994) at `ed288491c6e10a2db7c66b1a9b7a63db076441e3`. Keep the shared path and section references aligned with the sweep ghost records. The unmeasured sweep inputs remain pending.
On 2027-01-02, integrate [#994](https://github.com/TryUniCAD/Kit/commit/1a589661be498eeb7aa2a4fd55354a9f92e3e004). Retain the same encoder across the complete stream set, including both nested sweep records. Preserve joined stock dispatch, the exact coordinate search and the existing archive restore checks. No change to measured inputs or native scope.
Integrate [the revised parent](https://github.com/TryUniCAD/Kit/commit/fee4727aae92318550612e5331fc490ed3817cd6) after the [archive note directory limit](https://github.com/TryUniCAD/Kit/actions/runs/53303210605/job/165073499530). The product and integration source are unchanged.

### B08-GeneratedBlockSolids

Status is checking. [Task 365436201](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365436201) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-block-solids-01a2d14d`. [PR #994](https://github.com/TryUniCAD/Kit/pull/994) opened at `8dca0966cf81fcb6ae69faad23d81533133f4ee4` ([delivery 365442284](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365442284)). [Four strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedBlockSolids.md#evidence) reproduced the measured archives on Windows at `bfadb98415abe4376391a333832291626acee1fb`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#993](https://github.com/TryUniCAD/Kit/pull/993) at `f4f66be9c21bcf79d29ba8b736d18340c592f52f`.
Match every generated stream and derive the correct solid, measures and body ownership on plain and equation-sized blocks and one-edge distance chamfers. Cover strict and design-only reads, replay, altered files, exact writes, review, CI and candidate execution.
Integrate geometric construction from [#240](https://github.com/TryUniCAD/Kit/pull/240) with the shared archive reader on [#811](https://github.com/TryUniCAD/Kit/pull/811), [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). Keep [#258](https://github.com/TryUniCAD/Kit/pull/258) independent. Their writer and saved-file scopes remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#993](https://github.com/TryUniCAD/Kit/pull/993) at `3487c4bc5b5e96cb4e581247c4b200a58467b4a5`. Use the conic proof and the current encoder choices for generated sized and single-edge chamfered blocks. The body counts still require the stock and cut evidence.
On 2027-01-02, integrate [#993](https://github.com/TryUniCAD/Kit/commit/78b92369df45b95e78b077f86cbfafb2e1ad7f4f). Keep joined stock and exact coordinate recovery alongside the generated block reader. The original measured blocks and their guards are unchanged. Earlier Windows results remain bound to the measured revision.
Integrate [the revised parent](https://github.com/TryUniCAD/Kit/commit/2fd26c2760a3c6de150e1771d5186e61fe2a98b5) after the [chamfer note directory limit](https://github.com/TryUniCAD/Kit/actions/runs/53302296880/job/165070636147). The product and integration source are unchanged.
Integrate [the revised parent](https://github.com/TryUniCAD/Kit/commit/160a73e00d7e89f7488d7dda6993e3d313eab097) after the [archive note directory limit](https://github.com/TryUniCAD/Kit/actions/runs/53303210605/job/165073499530). The product and integration source are unchanged.

### B08-GeneratedConicSolids

Status is checking. [Task 365422811](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365422811) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-conic-solids-01a2d14d`. [PR #993](https://github.com/TryUniCAD/Kit/pull/993) opened at `f6faf1d98efa3178911cf8dd542d41d1466eb384` ([delivery 365430516](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365430516)). [Four strict readbacks](../Changes/Solidworks/Inspection/Model/SolidworksGeneratedConicSolids.md#evidence) reproduced the measured archives on Windows at `7ebf5db8c6b97e0fd4468d622a5a3a4e38e3917b`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#992](https://github.com/TryUniCAD/Kit/pull/992) at `c9f30b714835dace4cd4034d27c750c08c04f284`.
Require default strict SDK reads with exact topology, bounds, volume and centroid for five circle and three ellipse cases. Verify refusal of changed streams, raw extraction and changed readbacks. Retain the existing measured write guard. Shared candidate, approval and CI required.
Integrate geometric construction from [#237](https://github.com/TryUniCAD/Kit/pull/237) and [#239](https://github.com/TryUniCAD/Kit/pull/239) with the shared archive reader on [#811](https://github.com/TryUniCAD/Kit/pull/811), [#975](https://github.com/TryUniCAD/Kit/pull/975) and [#976](https://github.com/TryUniCAD/Kit/pull/976). Their writer and saved-file scopes remain separate.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.
On 2027-01-02, integrate [#992](https://github.com/TryUniCAD/Kit/pull/992) at `de36003740a6640021fc2f0f56b11d85156df4ce`. Match the measured encoder even on hosts with a different default. The strict geometry scope remains the generated circle and full ellipse.
On 2027-01-02, integrate [#992](https://github.com/TryUniCAD/Kit/commit/c18fb3824d4783ac7e3f9766402da0a83f702e52). Retain the joined stock route and common source validation. Include the unrounded millimetre quotient in the exact search for a binary centre. Retain the five original circle and three ellipse cases and add one offset circle. Earlier Windows results remain bound to their original revision.
Integrate [the revised parent](https://github.com/TryUniCAD/Kit/commit/b2d2ce8c42ce40d555c1f8993cf6f34f0f87ff50) after the [chamfer note directory limit](https://github.com/TryUniCAD/Kit/actions/runs/53302296880/job/165070636147). The product and integration source are unchanged.

### B08-ConicProfileEdit

Status is checking. [Task 365407796](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365407796) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-conic-edits-01a2d14d`. [PR #992](https://github.com/TryUniCAD/Kit/pull/992) opened at `7d6fd7305bb7aaa7e8e6d7f730a4d6e24ab19116` ([delivery 365412898](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365412898)). [All four profile edits](../Changes/Commands/Parts/SolidworksConicProfiles.md#evidence) reproduced their independently generated archives and Kit JSON on Windows at `c100d3b105864d4810c8360c3960ba6ab770a9a3`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#991](https://github.com/TryUniCAD/Kit/pull/991) at `142557510246e3b2d675ca6ba89544b4b346d54f`.
Change the centre and driving convention of a circle or the centre, radii and orientation of a full ellipse. Reproduce the four existing measured archives and verify source integrity, independent geometry and refusal through shared integration, CI and review.
This SDK child uses [#987](https://github.com/TryUniCAD/Kit/pull/987) and [#988](https://github.com/TryUniCAD/Kit/pull/988). The [circle](../../re/solidworks/records/CircleBossWriter2026.md) and [ellipse](../../re/solidworks/records/EllipseBossWriter2026.md) constructors in #811 and #975 and the CLI on #976 remain separate.
Existing measured Front Plane profiles only. No native session reserved. B-rep work and new catalogue qualification stay open.
On 2027-01-02, integrate [#991](https://github.com/TryUniCAD/Kit/pull/991) at `83f9bc565b32f6fbd7687672aebf36dd8eee9481`. The original conic profile and chamfer face markers still require independent source regeneration. Earlier evidence remains specific to the four files.
On 2027-01-02, integrate [#991](https://github.com/TryUniCAD/Kit/commit/7257f5f43ec74fc5af72624524a153fd1811e224). Keep the measured directions of both ellipses across the revised SDK transport and encoder startup checks. The four measured outputs and the profile edits are unchanged. Earlier Windows results remain bound to their original revision.
Integrate [the revised parent](https://github.com/TryUniCAD/Kit/commit/2e9fcb96ec7d16ed6158865a5dcae833446ed14f) after the [chamfer note directory limit](https://github.com/TryUniCAD/Kit/actions/runs/53302296880/job/165070636147). The product and integration source are unchanged.

### B08-ChamferDistanceEdit

Status is checking. [Task 365394000](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365394000) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-chamfer-edit-01a2d14d`. [PR #991](https://github.com/TryUniCAD/Kit/pull/991) opened at `301d0e4a0980cda8c671f26983e72d43b5cb3bf8` ([delivery 365402089](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365402089)). [Both chamfer edits](../Changes/Commands/Parts/SolidworksChamferPairs.md#evidence) reproduced their independently generated archives and Kit JSON on Windows at `1ccd85dcf2db3cff79319100bb0e95b966a06a1b`. Shared candidate execution is pending. Work on 2027-01-01 builds on [#990](https://github.com/TryUniCAD/Kit/pull/990) at `5a58cd0fe3dd18024fe8d0eafc4531be29edbb0e`.
[The two disclosed profiles](../../re/solidworks/records/ChamferWriter2026.md) share their block and edge. The first setback uses a different adjacent face in the second part.
Restore both disclosed chamfer projections from a change of distance mode and incident face. Require exact native archive hashes, source regeneration, independent geometry and refusal cases in shared integration, CI and review.
This SDK child uses [#987](https://github.com/TryUniCAD/Kit/pull/987) and [#988](https://github.com/TryUniCAD/Kit/pull/988). The writer on [#975](https://github.com/TryUniCAD/Kit/pull/975), CLI on [#976](https://github.com/TryUniCAD/Kit/pull/976) and the original [#240](https://github.com/TryUniCAD/Kit/pull/240) stay separate.
No native session or new catalogue qualification is claimed.
On 2027-01-02, integrate [#990](https://github.com/TryUniCAD/Kit/pull/990) at `2a5ac67eba8db5434785539d7133e4c3edf3401a`. Keep the source driver set and incident-face selection independent of the canonical size comparison. Prior measurements cover only the two disclosed profiles.
On 2027-01-02, integrate [#990](https://github.com/TryUniCAD/Kit/commit/4c4027ab3d06619bc03207a00e22e067d90f5a52). Retain the original chamfer distance pair and explicit face swaps after the SDK transport and encoder startup repairs. The chamfer implementation and integration cases are unchanged. Earlier Windows observations remain bound to their original revision.

### B08-DepthEquationEdit

Status is checking. [Task 365374747](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365374747) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-depth-equation-01a2d14d`. [PR #990](https://github.com/TryUniCAD/Kit/pull/990) opened at `5af62a98382d52ad09cc15e0064015b6613e8019` ([delivery 365382728](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365382728)). [Both directions](../Changes/Commands/Parts/SolidworksDepthLink.md#evidence) matched the measured native digests and independent Kit JSON targets on Windows at `deeef0a1bbe2702cec00132abef73890cd2bc8f5`. The shared candidate is pending. Work on 2027-01-01 builds on [#989](https://github.com/TryUniCAD/Kit/pull/989) at `2c0c2f49689e72f33b2f8fb947a290e37a013a92`.
The [existing measured pair](../../re/solidworks/records/SizedRectangleWriter2026.md) has the same dimensions and locator with two different driver roles. [#258](https://github.com/TryUniCAD/Kit/pull/258) owns the original writer.
Link and release depth in editable Kit JSON while preserving original provenance. Verify both measured target hashes, source regeneration, changed drivers and rejection cases in shared integration, CI and review.
Offline SDK change only. No native session requested. No new writer, native or catalogue qualification.
On 2027-01-02, integrate [#989](https://github.com/TryUniCAD/Kit/pull/989) at `949f67dacf5882f826283a9cc321dd2ad3378ff9`. Preserve both compressor selections during canonical regeneration. The measured transitions remain the same two specific files.
On 2027-01-02, integrate [#989](https://github.com/TryUniCAD/Kit/commit/52461d10a8e9e94ff28e179d9fd9463d87097224). Retain the existing two measured targets across the new SDK transport checks and encoder startup changes. The equation code and integration cases are unchanged. Earlier Windows results apply to their original revision. No new SOLIDWORKS session.

### B08-ConfigGrammar

Status is cancelled. [Task 366048725](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=366048725) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-config-grammar-01a2d14d`. No separate delivery. The 2027-01-02 task depended on [#982](https://github.com/TryUniCAD/Kit/pull/982) at `e237ad73f452c20a951e46400826ba796c4fb4e2`.
Original exit was to make the registered configuration grammar available before guarded part operations. Keep fresh layout tables and existing file, donor, model and measurement guards. Exercise the public strict reader with an in-memory part and no new file access in the shared queue. Verify the #976 writer path separately on its integrated candidate. No archive layout change, publishing expansion or catalogue credit.
The [#976 candidate](https://github.com/TryUniCAD/Kit/actions/runs/53276848251/job/164990629714) on `3127f5f7cf8ae0c2e586717fa64e33aae02de2dc` opened the configuration grammar under the publication guard. Keep Stephen316’s readback and #121’s grammar research independent. No native resource, reserved information or layout discovery.
[Stephen316’s correction](https://github.com/TryUniCAD/Kit/commit/6e1d2b00a2e4c1eb9721cd77fc10e0715fa78d13) superseded the task before implementation. The [import under guard](https://github.com/TryUniCAD/Kit/actions/runs/53278355591/job/164995112324) on `7cbf6c619321098a7dc159245fb63159b7c3d6d4` also needed a file read. [Stephen316’s follow-up](https://github.com/TryUniCAD/Kit/commit/2443bbfc6663011e1189a97af7c9b3acc103e0bd) caches the immutable bytes on first use. Both the [compatibility shard](https://github.com/TryUniCAD/Kit/actions/runs/53282353735/job/165007784746) and [publication cases](https://github.com/TryUniCAD/Kit/actions/runs/53282353813) passed on `f1d6d4f1b193abcbd1dc61379656c096b5d2d2d4`. That leaves first use from JSON alone separate. No qualification is claimed here.

### B08-GeneratedPartSdk

Status is checking. [Task 365297496](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365297496) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-generated-sdk-01a2d14d`. [PR #987](https://github.com/TryUniCAD/Kit/pull/987) opened at `e9b22ed6f25e0ae022d82d219b9c96a58eb2d6c9` ([delivery 365302019](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365302019)). Work on 2027-01-01 builds on [#985](https://github.com/TryUniCAD/Kit/pull/985) at `3c8349c903987a9661df5bd717ccc87553ce9725` containing [#976](https://github.com/TryUniCAD/Kit/pull/976) at `4daec126f2075a298984303d91825d5f6d028b67`.
Integrate the SDK routes from [#979](https://github.com/TryUniCAD/Kit/pull/979) and [#982](https://github.com/TryUniCAD/Kit/pull/982) at `ad84f2b289e969dcac4c0bcad24029a3ac9f733b` with the multi-family writer on this separate branch. Both routes have since landed on main and are present through [#986](https://github.com/TryUniCAD/Kit/pull/986). Stephen316 retains CLI ownership.
The Windows export from #988 at `dc95e39219cf2719df06c3ba1beaba883286cbae` using #987 at `6cdcd4c8dfd45b9d82b607e5adf62dce49ba30c9` stopped at the generic JSON guard for a measured through-all cut. Repair the qualified projection while retaining generic depthless refusals.
The [subsequent Windows export](https://github.com/TryUniCAD/Kit/commit/68b88329159550d83f6267e2475d5f4d813b8695) with `eeed1f80637054be59454adb6446e57cd1ce2485` from #987 reproduced the through-all measurement along with twelve other classic-compression outputs. This was an offline generation run.
Following [the API boundary failure on #979](https://github.com/TryUniCAD/Kit/actions/runs/53163386635/job/164629336150), move all concrete adapter selection and publication into qualified conversion. The revised branch needs its own checks and review.
Require exact JSON field identity before returning a measured projection and empty seekable destinations for measured streams. Expose coherent driving-size edits, require canonical JSON and an exact measured file for each publication. Measured file and typed SDK round trips, coherent dimension edits and rejection coverage with integration, CI and review evidence.
No exclusive CAD resource requested. Candidate integration and native acceptance remain outstanding.
On 2027-01-02, integrate [#985](https://github.com/TryUniCAD/Kit/pull/985) at `274dad29f9782e924442c0ebd55a40b03f90ff93`. The integrated writer is #976 at `4bb792280cd6473fb119f0064cd9c0549d6658d4`. Retain the previous SDK evidence at its tested revisions. No new SOLIDWORKS runs.
On 2027-01-02, integrate [#985](https://github.com/TryUniCAD/Kit/pull/985) at `784fb2bd5879fa924bd30f44928893c7374e7342`. The [#976 conversion prerequisite](https://github.com/TryUniCAD/Kit/actions/runs/53282353813) landed at `f1d6d4f1b193abcbd1dc61379656c096b5d2d2d4`. Import the writer selection and projections with the API. Keep registry access inside publication so the CLI can import first. Previous evidence stays bound to its revisions. No new SOLIDWORKS session or family qualification.
Integration after [#985](https://github.com/TryUniCAD/Kit/commit/0e34081d5f5e977aa080b070a18d3f786db9dcdd) and [#1040](https://github.com/TryUniCAD/Kit/pull/1040) preserves the guarded JSON restore and dispatch boundaries. No new SOLIDWORKS session or family qualification.

Candidate `a29ed1623b136691c6d7afab410cbd09189faf6f` at head `f126fcf8baefbbce2b13ebb4dcf4bcda06501f2d` failed [six measured SDK comparisons](https://github.com/TryUniCAD/Kit/actions/runs/53293401174/job/165043203697). The driver now compares matching input forms and checks that only the source path differs across forms. Queue acceptance remains open.

On 2027-01-02, integrate [#768](https://github.com/TryUniCAD/Kit/commit/b225efcc85427da087190ee8b5b7805795489cb6) after the [SDK queue timeout](../Changes/Commands/Parts/SolidworksGeneratedPartSdk.md#second-queue-attempt). Candidate `50d62ffa6e6c0bb4e284bb9a4afa24d289a48702` passed the 13 selected cases on Linux and in file compatibility. The board script scan was cancelled after the queue timeout. A fresh candidate remains necessary.

### B08-ColdProcess

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1040#pullrequestreview-6589673877) covered excerpts at `4b4aab7db494da144b90e785bed194b1e7fa0d47`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53289357947) passed at `53e56b29b792cbc13767d85360277bfab7985af1`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/53e56b29b792cbc13767d85360277bfab7985af1) is `53e56b29b792cbc13767d85360277bfab7985af1`.
[Integration reports](../Changes/Solidworks/Construction/MeasuredJsonProcess.md#accepted-offline-delivery) record the exact limits. Windows SDK bea4aae43f2110a209d260394c40212a46bb223f reproduced both measured Skew and Step files from editable JSON on two Python runtimes. The queue passed 15 selected Linux cases, eight Windows cases and 15 compatibility cases. Each route included the four fresh process checks. No new SOLIDWORKS session or catalogue acceptance.

[Task 366100703](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=366100703) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-cold-process-01a2d14d`. [PR #1040](https://github.com/TryUniCAD/Kit/pull/1040) opened at `5f456b609af1763542504fb92f85a4fc3a7dd860` ([delivery 366108793](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=366108793)). Work on 2027-01-02 depends on [#976](https://github.com/TryUniCAD/Kit/pull/976) at `f1d6d4f1b193abcbd1dc61379656c096b5d2d2d4` and [#982](https://github.com/TryUniCAD/Kit/pull/982) at `e237ad73f452c20a951e46400826ba796c4fb4e2`.
Use the public writer and adapter in a new interpreter for each measured Skew and Step document with only JSON and measurements as input. Require identical measured bytes, one target creation, unaltered refusal sinks and zero runtime reads inside the existing audit. Keep configuration tables fresh. Preserve the same package grammar, neutral geometry and receipt gates. No new family, donor data, native session or catalogue qualification.
The [#976 limitation](../Gotchas/Conversion/Solidworks/ColdPublicationLayout.md) is specific to the first read in a fresh interpreter. Keep B08-ConfigGrammar cancelled. Reuse the registered shape of the [configuration grammar](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/src/convert/adapters/solidworks/Config/RootRules.py) without taking over #121, its generation research or its native claims. No native resource.
[Windows exports](../Changes/Solidworks/Construction/MeasuredJsonProcess.md#evidence) · Windows SDK bea4aae43f2110a209d260394c40212a46bb223f exported editable Skew and Step documents with Python 3.13.0 and 3.14.6. A second interpreter for each runtime reconstructed the native files from JSON and matching measurements. All four SHA-256 digests matched their original files and published receipts. The JSON carried no binary fields. The SDK reported no drops. No new SOLIDWORKS session, independent holdout or native qualification. The guarded subprocess cases await the shared queue.

### B08-JoinedAxisRead

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1030#pullrequestreview-6589087655) covered excerpts at `8007aa21327957b213632849cb7976bd65182476`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53274144641) passed at `1677557428696a4228b22fe91c8dba2a2febe67f`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/1677557428696a4228b22fe91c8dba2a2febe67f) is `1677557428696a4228b22fe91c8dba2a2febe67f`.
[Integration reports](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedAxisReadback.md#accepted-offline-delivery) record the exact limits. Both direct support references and finite endpoints on generated joined stock. All 32 Windows reads kept the raised boss as the body owner. Fourteen targeted Linux cases passed after moving the helper inside the intended test calls on 8007aa213279. No new SOLIDWORKS session, publication or catalogue qualification.

[Task 365902905](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365902905) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-joined-axis-read-01a2d14d`. [PR #1030](https://github.com/TryUniCAD/Kit/pull/1030) opened at `17c88cb95a83843a452c3026fc37c4e0d7180ba3` ([delivery 365935092](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365935092)). Work on 2027-01-02 depends on [#1025](https://github.com/TryUniCAD/Kit/pull/1025) at `d1692dda634ee387e57a7f433e9608aeeab5c8e4` and [#1022](https://github.com/TryUniCAD/Kit/pull/1022) at `d7d3f71578fedc37d98a369164351d5e92186667` for development and both acceptances for integration.
Recover both principal selections by native identity, the finite endpoints and dependent history without changing the solid owner. Reproduce the ordered streams for the exact generated graph before exposing editable data. Check full, design and inconsistent inputs through the shared suite. Exclude patterns, saved sources, publication and native acceptance.
Keep [the disclosed support measurements](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternFiniteHinge2026.md) separate from the #243 pattern, #802 saved reader and CadCampaign20261204. No new capture, reserved data or native resource.

[Axis readback](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedAxisReadback.md#evidence) records both projections. Windows SDK 7b99aaeb5b82c65f2f5897211e5a213321f90f86 recovered the two direct plane selections, axis and both metre depths through 32 JSON exports from 16 generated part archives at 3e3b67478207ffbbd5b283fc3da87de161d519ce. The endpoints matched the source vectors, the raised boss remained the body owner and calculated volumes and areas agreed exactly on Python 3.13.0 and 3.14.6. Shared candidate results are recorded above. No new SOLIDWORKS session, publication or native qualification.

Integration uses #1025 at eeebe3f0ce07711a380f7929b378cf5c59a3f406 after #1022 landed on main at 8003be1ec9f402eeefdad8566120e729de18196b.

### B08-JoinedEdits

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1023#pullrequestreview-6588913905) covered excerpts at `7ab509c0e4f231b490aabf6611ef822abbf34b0b`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53268946099) passed at `b915be6391cdb79542501131fd113bdfd0a12bd4`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/b915be6391cdb79542501131fd113bdfd0a12bd4) is `b915be6391cdb79542501131fd113bdfd0a12bd4`.
[Integration reports](../Changes/Commands/Parts/SolidworksJoinedEdits.md#accepted-offline-delivery) record the exact limits. Both driver depths and rectangular profiles on a generated joined plate and boss. 128 Windows edits restored their original design, with matching full and design-only previews. All nine targeted Linux edit cases and the API import boundary passed. No saved-source, native session, publication or catalogue qualification.

[Task 365854126](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365854126) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-joined-edits-01a2d14d`. [PR #1023](https://github.com/TryUniCAD/Kit/pull/1023) opened at `ec1a12bd062855f66cab908dc83f1df22b06d9a5` ([delivery 365859063](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365859063)). Work on 2027-01-02 builds on [#1022](https://github.com/TryUniCAD/Kit/pull/1022) at `169df651442ba0bd754dd3abdd1f65eba9646310`.
Edit the two rectangular sketch bounds in millimetres and both blind depths by independent driver identity. Validate the complete original on full and design-only inputs. Authenticate the editable JSON by regenerating the original without archive bytes. Preview the resulting solid and require exact restoration. Require refusal cases and shared queue checks. Exclude general booleans, patterns, saved sources, publication and native acceptance.
Use the [generated join reader](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedJoinedSolids.md) and its disclosed designs. No reserved data or native resource. The campaign, original source selection and measured publication remain separate.
[Joined depth, placement and preview](../Changes/Commands/Parts/SolidworksJoinedEdits.md) · Windows SDK 649a1492c076dbab93c42c04623611bf6b388530 used both reads of 16 archives from bde48c7a8f0501ecd9c9f4311a27bcea38e83aa1. All 128 depth, profile and combined edits restored their exact baseline JSON after reloading. All 64 full and design-only pairs produced identical edited and preview hashes. Maximum absolute differences below 2.33e-10 mm³, 1.46e-11 mm² and 1.14e-13 mm per centroid coordinate. Shared candidate results are recorded above. No new SOLIDWORKS session, public file writing or native qualification.

### B08-JoinedAxis

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1025#pullrequestreview-6588536479) covered excerpts at `eeebe3f0ce07711a380f7929b378cf5c59a3f406`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53264442783) passed at `3b7a7dba5c5bc7eb4837e00fad5440e662ae55a5`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/3b7a7dba5c5bc7eb4837e00fad5440e662ae55a5) is `3b7a7dba5c5bc7eb4837e00fad5440e662ae55a5`.
[Integration reports](../Changes/Solidworks/Construction/JoinedIntersectionAxis.md#accepted-offline-delivery) record the exact limits. Finite Top and Right intersection axis on two joined rectangular bosses. Twelve endpoint comparisons agreed exactly on the two Windows encoders. Six targeted Linux axis cases passed. CheckSupplement also passed on this candidate following an intermittent failure on 85009ec8416d. No saved-source, pattern, native session, publication or catalogue qualification.

[Task 365872467](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365872467) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-joined-axis-01a2d14d`. [PR #1025](https://github.com/TryUniCAD/Kit/pull/1025) opened at `72363303d4e64f617f4f1d1ff69b47e74e0a5766` ([delivery 365878465](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365878465)). Work on 2027-01-02 depends on [#1021](https://github.com/TryUniCAD/Kit/pull/1021) at `5596076595f2a692d552f9ed1a64d371c1e415b5` for development and its acceptance for integration.
Generate an ordered Top and Right intersection axis on origin-based Front stock with an interior raised boss. Check derived finite endpoints and typed principal references against the disclosed independent observations. Serialize and re-read the generated graph with the shared layout path, with deterministic comparisons and integration coverage. Exclude patterns, angled planes, vendor saves, public writing and native qualification.
Use the [disclosed support measurements](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternFiniteHinge2026.md) and [existing constructor evidence](https://github.com/TryUniCAD/Kit/blob/4ae882fc962da90e62f6aae29736a4ee5a2aa00e/src/convert/adapters/solidworks/Archive/Construction/Datums/MakeHingeMut.py). Preserve the distinct #243 pattern, #802 saved reader and CadCampaign20261204 owners. No campaign, reserved data or native resource.
[Axis evidence](../Changes/Solidworks/Construction/JoinedIntersectionAxis.md#evidence) records the generated graph. Windows SDK 3e3b67478207ffbbd5b283fc3da87de161d519ce generated and decoded 16 candidates for four designs on Python 3.13.0 and 3.14.6 with metre and millimetre drivers. All 12 comparisons against the three disclosed finite endpoint pairs agreed exactly. Both headers record both bosses followed by the axis. Ten logical streams agree across runtimes and each same-runtime unit pair has identical physical bytes. Shared candidate results are recorded above. No new SOLIDWORKS session, public file writing, vendor save or native qualification.

### B08-JoinedSolids

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1022#pullrequestreview-6588321255) covered excerpts at `7302324d1508d55de2d42e137b1e4c6cdea53d6f`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53255324328) passed at `8003be1ec9f402eeefdad8566120e729de18196b`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/8003be1ec9f402eeefdad8566120e729de18196b) is `8003be1ec9f402eeefdad8566120e729de18196b`.
[Integration reports](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedJoinedSolids.md#accepted-offline-delivery) record the exact limits. Seven joined SDK cases and the isolated wheel import check passed across eight Linux shards. All eight native file compatibility shards passed. The candidate repaired both the partial read failures on c184902494cb84802e8fef4bbe92486937693d2c and eager writer import on 44e4807739d405319e14242a54f47a03b378b606. No new SOLIDWORKS session, publication or catalogue qualification.

[Task 365837093](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365837093) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-joined-solids-01a2d14d`. [PR #1022](https://github.com/TryUniCAD/Kit/pull/1022) opened at `423251e726ec036071935ae80ea56d93c7ebcdb4` ([delivery 365842845](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365842845)). Work on 2027-01-02 builds on [#1021](https://github.com/TryUniCAD/Kit/pull/1021) at `a1877e25846d4c72d8883e3483f055f10e5bf849`.
Recover both rectangle loops and absolute depths with an explicit join and the sole surviving body. Verify the entire regenerated archive stream sequence before admitting the generated interpretation. Build the planar ledge, joined BREP and measures in the full read. Require strict refusals and shared candidate checks. Exclude general booleans, vendor saves, publication and native acceptance.
Use the [joined boss preparation rules](../Changes/Solidworks/Construction/StandaloneJoinedBoss.md) and their disclosed designs. No reserved data or native resource. The campaign, original source selection and measured publication remain separate.
[Joined geometry and readback](../Changes/Solidworks/Inspection/Parts/Curves/GeneratedJoinedSolids.md) · Windows SDK bde48c7a8f0501ecd9c9f4311a27bcea38e83aa1 recovered two independent metre depths and both constrained rectangles through 32 JSON exports from 16 archives by 64fc911338b1dd0e623a5a709b1aa135b27bcfe8. Both Python runtimes returned one 11-face solid per full read. Maximum absolute differences against the inputs were 5.83e-11 mm³ or less in volume, zero in area and 2.85e-14 mm or less per centroid coordinate. Shared candidate results are recorded above. No new SOLIDWORKS session, pattern or native qualification.

### B08-JoinedBoss

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1021#pullrequestreview-6587924085) covered excerpts at `5596076595f2a692d552f9ed1a64d371c1e415b5`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53247067179) passed at `3c05335716e0b3706b49766f27e41eea138ee299`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/3c05335716e0b3706b49766f27e41eea138ee299) is `3c05335716e0b3706b49766f27e41eea138ee299`.
[Integration reports](../Changes/Solidworks/Construction/StandaloneJoinedBoss.md#accepted-offline-delivery) record the exact limits. All 21 joined-boss Linux cases passed on the accepted candidate. The first candidate 94168bbdb27b5efbe9385632e83b4e8cfe2ebb96 exceeded the 300 s Windows CheckNestedLink limit at https://github.com/TryUniCAD/Kit/actions/runs/53246003790/job/164892129847. The same check passed unchanged in 211.75 s on the fresh candidate at https://github.com/TryUniCAD/Kit/actions/runs/53247067045/job/164895548275. No new SOLIDWORKS session, public file writing or catalogue qualification.

[Task 365823654](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365823654) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-joined-boss-01a2d14d`. [PR #1021](https://github.com/TryUniCAD/Kit/pull/1021) opened at `278e3a4cb0d424652c86847648795b06cf7f2241` ([delivery 365835122](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365835122)). Work on 2027-01-02 builds on [#975](https://github.com/TryUniCAD/Kit/pull/975) at `49091ef8a1a7747d4ad4fc2b1665fab5ddb2d890`.
Generate an internal SOLIDWORKS part candidate with two independent forward blind depths from one Front plane. The second rectangle stays strictly inside the first footprint and extends above it. Keep the actual consumed stock reference and result atom, independent dimensions, translated bounds and creation history. Require before and after comparisons for the disclosed standalone stock cases, refusal coverage and shared queue acceptance. Exclude patterns, saved body imports, publication and native qualification.
Use the [raised stock ownership](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternRaisedSeed2026.md) and [translated placements](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternPlacedStock2026.md). Keep #243 pattern work and A12d measurements independent. No reserved data or native resource.
[Preparation and limits](../Changes/Solidworks/Construction/StandaloneJoinedBoss.md) · Windows SDK 64fc911338b1dd0e623a5a709b1aa135b27bcfe8 generated and reread 16 archives for four joined pairs and four taller designs on Python 3.13.0 and 3.14.6. Identical decoded streams across runtimes. Both translated controls reproduce all five historical graph streams using their original metre-valued drivers. Both physical header owners, 21 roots, retired plate and active result retained. Tightening the consumed atom flag and class kept all 16 archive hashes from 97b1182c092b539db7bb8520293fc876d3fde050. Shared candidate results are recorded above. No new SOLIDWORKS session, public writing or native qualification.

### B08-DrawingReferences

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1019#pullrequestreview-6587628888) covered excerpts at `b070a1ea0f7afe663622d3099388f3617ad52d6b`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53238341191) passed at `35161155c67c413517117b371234fea93d06a098`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/35161155c67c413517117b371234fea93d06a098) is `35161155c67c413517117b371234fea93d06a098`.
[Integration reports](../Changes/Solidworks/Inspection/Drawings/SolidworksDrawingReferences.md#accepted-offline-delivery) record the exact limits. Matched saved external part paths across 12 drawings and 21 views. Three external sheet format references. All 79 drawing cases passed on the Linux candidate, including two synthetic same-name parts in different folders. No drawing conversion or new native acceptance.

[Task 365805162](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365805162) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-drawing-references-01a2d14d`. [PR #1019](https://github.com/TryUniCAD/Kit/pull/1019) opened at `97da98d3604702b4301938a40f011d9e75bef095` ([delivery 365812613](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365812613)). Work on 2027-01-02 builds on [#1002](https://github.com/TryUniCAD/Kit/pull/1002) at `68403906c4520947528b998bd7c09afed7898d0c`.
Compare the native drawing directory with sheet and view ownership, retain explicit external format references, and reject inconsistent links. Exercise multi-sheet and multi-view controls, including malformed inputs, with integration coverage and shared candidate execution. Do not follow saved paths or infer positions, view scales or native qualification.
Use the [saved drawing inventory](../Changes/Solidworks/Inspection/Drawings/SolidworksSheetInventory.md) with its disclosed controls and the existing header directory reader. Keep #121 single-sheet layout research and construction independent. No reserved data or native resource.

[Offline inspection](../Changes/Solidworks/Inspection/Drawings/SolidworksDrawingReferences.md#evidence) at `5daa38dafef2db5975abb448950b6022fb716590` matched 21 views to the external directory across 12 drawings and retained three format paths. Shared candidate verification remains open.

### B08-DrawingInspection

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1002#pullrequestreview-6586912608) covered excerpts at `017a8353c20347ca31ec1e077961a3cb54a46bc2`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53221750391) passed at `68403906c4520947528b998bd7c09afed7898d0c`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/68403906c4520947528b998bd7c09afed7898d0c) is `68403906c4520947528b998bd7c09afed7898d0c`.
[Integration reports](../Changes/Solidworks/Inspection/Drawings/SolidworksSheetInventory.md#accepted-offline-delivery) record the exact limits. Windows SDK b17f6dfe43ba21e216f5423a522f6a2e67f152a2 read all 12 original drawings with 14 sheets and 21 model references. All 64 selected Linux SDK cases passed across 46 shards, including view ownership, exact scale, configuration references and malformed archives. Saved metadata only. No drawing conversion, new native session or catalogue qualification.

[Task 365514432](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365514432) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-drawing-inspection-01a2d14d`. [PR #1002](https://github.com/TryUniCAD/Kit/pull/1002) opened at `a1cc57d73a559b79c81d433c30846c20dd308180` ([delivery 365523331](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365523331)). [Saved drawing inspection](../Changes/Solidworks/Inspection/Drawings/SolidworksSheetInventory.md#evidence) produced 12 inventories, 14 sheets and 21 saved model links at `896ba5fcb20861ef730ff071fe21376c81c2fc49`. The [configuration inventory](../../re/solidworks/SheetInventory/WindowsViewInventory.json) at `b17f6dfe43ba21e216f5423a522f6a2e67f152a2` adds all 21 selected configuration IDs and preserves each original field. Shared candidate results are recorded above. Work on 2027-01-01 starts from [main at a0d498d74144](https://github.com/TryUniCAD/Kit/commit/a0d498d74144f7be0dcb7dd6a00b7312aeedd184).
Inspect positive drawing identity, sheet dimensions, scale and saved view references for the multi-sheet and multi-view controls. Require malformed input refusals, shared candidate execution, CI and review. No conversion or native acceptance.
Use the [historical controls](https://github.com/TryUniCAD/Kit/tree/354e443f662586f8104da3589f4f95f2d28275e7/re/solidworks/examples/Drawings) from closed [#108](https://github.com/TryUniCAD/Kit/pull/108). Keep [#121](https://github.com/TryUniCAD/Kit/pull/121) independent. No conversion, layout synthesis or new binary inference.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-AssemblyConfigLinks

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/984#pullrequestreview-6585447241) covered excerpts at `00aca1178bfd4958afaccbf7b70f61da63590447`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53184935905) passed at `a0d498d74144f7be0dcb7dd6a00b7312aeedd184`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/a0d498d74144f7be0dcb7dd6a00b7312aeedd184) is `a0d498d74144f7be0dcb7dd6a00b7312aeedd184`.
[Integration reports](../Changes/Solidworks/Inspection/Assemblies/AssemblyConfigurationLinks.md#accepted-offline-delivery) record the exact limits. Offline assembly configuration selection only. All five selected Linux cases passed, including repeated paths, embedded views and isolated missing configurations. No new native session or catalogue qualification.

[Task 365252763](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365252763)
belongs to `fyoz` with OpenAI Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d on
`codex/sw-assembly-config-01a2d14d`. Delivery is [PR #984](https://github.com/TryUniCAD/Kit/pull/984) ([project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365257928)).
The January 1 window covers selecting each referenced part configuration
when assembly definitions share a source. It depends on the SDK part
configuration reader, [#404](https://github.com/TryUniCAD/Kit/pull/404)
and [#943](https://github.com/TryUniCAD/Kit/pull/943). Exit requires SDK
reads, selection failures isolated by configuration, neutral JSON replay,
review, CI and merge-group evidence. No native session is reserved.
Nested assembly switching, mates, writing, broader B07 semantics and native
acceptance remain separate.
[Assembly configuration links](../Changes/Solidworks/Inspection/Assemblies/AssemblyConfigurationLinks.md)

### B08-PlanningInputs

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1012#pullrequestreview-6586715244) covered excerpts at `6040e354952ce9a1dab49401904e756537ce085d`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53218618147) passed at `169793e7594e2d59b48bb6d5d7cc880056945a28`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/169793e7594e2d59b48bb6d5d7cc880056945a28) is `169793e7594e2d59b48bb6d5d7cc880056945a28`.
[Integration reports](../Changes/Planning/InterchangePlanningInputs.md#accepted-offline-delivery) record the exact limits. Planning inputs only. All 18 selected Linux cases passed, including duplicate detection, both review budgets and the previously timed-out coordination process. No new native session or catalogue qualification.

[Task 365623636](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365623636) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-planning-inputs-01a2d14d`. [PR #1012](https://github.com/TryUniCAD/Kit/pull/1012) opened at `68b6ae9082d7ae0e52dbec0a6a9b139a45935e2d` ([delivery 365628419](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365628419)). [Planning input evidence](../Changes/Planning/InterchangePlanningInputs.md#evidence) at `73b069d58828a4712283dacd2a089ac62748e7e2` retained 130 tasks, 124 links and all 5,463 board items. Shared candidate results are recorded above. Work on 2027-01-01 builds on [#1000](https://github.com/TryUniCAD/Kit/pull/1000) and [#1001](https://github.com/TryUniCAD/Kit/pull/1001).
Split the ordered planning records into tracked inputs. Retain every task, link, schedule, status and evidence field, validate the combined graph, protect schedule exports and pass the existing reconstruction and queue checks.
Keep the [combined review limits](../Gotchas/Ci/Testing/PlanningReviewCombinedInputs.md) for all subsequent SOLIDWORKS work. No CAD resource requested or catalogue status changed.

### B08-NestedMatePaths

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1020#pullrequestreview-6587753059) covered excerpts at `90703c5c7c63b8b1d17d7458676358215d81ff6e`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53242026412) passed at `c6437e861ebe025403701e71b44b9f97fbea4e76`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/c6437e861ebe025403701e71b44b9f97fbea4e76) is `c6437e861ebe025403701e71b44b9f97fbea4e76`.
[Integration reports](../Changes/Solidworks/Inspection/Assemblies/NestedMatePaths.md#accepted-offline-delivery) record the exact limits. All six Linux mate source cases passed including the new nested alias and ambiguous path case. The wider assembly selection passed 22 calls with 15 skipped for absent external corpora (8 random, 6 conrod, 1 companion). First candidate fda213035074bbfa172f4cdd22f356b5b61262df failed CheckWinLogs on Windows. The same case passed in the fresh candidate in 7.78 s (https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18443570516). No native session or catalogue qualification.

[Task 365813973](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365813973) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-nested-mate-paths-01a2d14d`. [PR #1020](https://github.com/TryUniCAD/Kit/pull/1020) opened at `8bb991e22204d61d52d8632422dd688668b91495` ([delivery 365820520](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365820520)). Work on 2027-01-02 builds on [#1001](https://github.com/TryUniCAD/Kit/pull/1001) at `34ee9fc80b237a0bf35d7e9902976deee84c1e30`.
Keep an ambiguous nested mate occurrence from aborting a partial import after definition and item mapping. Preserve strict refusal, valid parent mates, groups and payloads, and identify the failed child. Exercise the SDK, deferred loading, JSON, shared CI and the queue. No new interpretation of unmatched labels, reference decoding or assembly writing.
Use the [pinned nested assembly sources](../Changes/Solidworks/Inspection/Assemblies/NestedMateSources.md) and the existing occurrence mapper. Keep #236, #242 and #261 independent. No new reserved data or native resource. The disclosed #1001 pair remains regression-only.

[Path resolution](../Changes/Solidworks/Inspection/Assemblies/NestedMatePaths.md#evidence) at `0c2f73c68444db74387fb53709a351fc70498e97` is ready for shared verification of partial and strict imports. Assembly writing and native verification remain outside this child.

### B08-NestedMateSources

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1001#pullrequestreview-6586164219) covered excerpts at `9d8b2649004d81bbbbba4867dfc53bc66ebf7bb0`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53203040519) passed at `34ee9fc80b237a0bf35d7e9902976deee84c1e30`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/34ee9fc80b237a0bf35d7e9902976deee84c1e30) is `34ee9fc80b237a0bf35d7e9902976deee84c1e30`.
[Integration reports](../Changes/Solidworks/Inspection/Assemblies/NestedMateSources.md#accepted-offline-delivery) record the exact limits. Offline linked child revisions only. All five selected Linux cases passed, including one child read, linked mates and isolation of missing, truncated or configuration-mismatched children. No native session or catalogue qualification.

[Task 365503282](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365503282) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-nested-mate-sources-01a2d14d`. [PR #1001](https://github.com/TryUniCAD/Kit/pull/1001) opened at `d2e1759549033b8127efa88ccad6177922532e1b` ([delivery 365508956](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365508956)). [Nested mate sources](../Changes/Solidworks/Inspection/Assemblies/NestedMateSources.md#evidence) use linked revisions at `a28b4b8ad826b0c9ad6e462eff53fdad8d58d172`. Shared candidate results are recorded above. Work on 2027-01-01 builds on [#1000](https://github.com/TryUniCAD/Kit/pull/1000) at `9a75bfbb398b4c5f584face2602143a03ea66e98`.
Use the linked child bytes for mate extraction and isolate missing, unreadable or mismatched nested sources on partial SDK reads. Cover linked and deferred modes, JSON, review, CI and a shared candidate.
Preserve deferred assembly reads. [#236](https://github.com/TryUniCAD/Kit/pull/236), [#242](https://github.com/TryUniCAD/Kit/pull/242), [#261](https://github.com/TryUniCAD/Kit/pull/261) and [#200](https://github.com/TryUniCAD/Kit/pull/200) retain their scopes. No switching, writing or new format inference.
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-AssemblyOccurrencePaths

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/1000#pullrequestreview-6586034612) covered excerpts at `93a0696e43d050fcffe705fe5e4c168db8a16376`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53199706246) passed at `9bf5c1dbb704f0d1277fe64cf373f8c86999154a`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/9bf5c1dbb704f0d1277fe64cf373f8c86999154a) is `9bf5c1dbb704f0d1277fe64cf373f8c86999154a`.
[Integration reports](../Changes/Solidworks/Inspection/Assemblies/SolidworksExpandedPaths.md#accepted-offline-delivery) record the exact limits. Offline expanded paths only. Both selected Linux cases passed, preserving native instance chains for overlapping labels and names containing separators. No new native session or catalogue qualification.

[Task 365496770](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365496770) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d, OpenAI.
Branch `codex/sw-assembly-occurrence-paths-01a2d14d`. [PR #1000](https://github.com/TryUniCAD/Kit/pull/1000) opened at `e4cd536e1c5834c373ce53e828da369e2779ec0b` ([delivery 365502133](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365502133)). [Expanded paths](../Changes/Solidworks/Inspection/Assemblies/SolidworksExpandedPaths.md#evidence) use native IDs at `d90faa882df972e92161698aa92dcc152c2ce8fa`. Shared candidate results are recorded above. Work on 2027-01-01 builds on [#986](https://github.com/TryUniCAD/Kit/pull/986) at `0d7e7520fd8395e7902cdadd890b08da3f19b47f`.
Preserve exact occurrence IDs along each expanded branch and each mate owner path despite alias collisions. Require strict SDK and JSON evidence, review, CI and a shared candidate.
Use generated component paths for display only. Do not change the mate string resolver or the separate work on [#236](https://github.com/TryUniCAD/Kit/pull/236), [#242](https://github.com/TryUniCAD/Kit/pull/242) and [#261](https://github.com/TryUniCAD/Kit/pull/261).
No native session reserved. Prior native measurements apply only to their exact outputs. No change to ownership or qualification of catalogue families.

### B08-NestedMateLinks

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/986#pullrequestreview-6585610916) covered excerpts at `0d7e7520fd8395e7902cdadd890b08da3f19b47f`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53189194286) passed at `0af1d79bd79db82faa354ede96c50fd07f7c06c0`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/0af1d79bd79db82faa354ede96c50fd07f7c06c0) is `0af1d79bd79db82faa354ede96c50fd07f7c06c0`.
[Integration reports](../Changes/Solidworks/Inspection/Assemblies/NestedMateOwners.md#accepted-offline-delivery) record the exact limits. Offline nested mate mapping only. Four selected Linux cases passed, preserving all 124 mates and 288 entities on the duplicate-name control and isolating conflicting, ambiguous and case-only child references. No new native session or catalogue qualification.

[Task 365278993](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365278993) belongs to fyoz, Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d on OpenAI, branch `codex/sw-nested-mates-01a2d14d`.
[PR #986](https://github.com/TryUniCAD/Kit/pull/986) opened at `c8fd52c1c07770e72ae86dea438d338f229604cb` ([delivery 365283417](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365283417)). Work on 2027-01-01 depends on [#404](https://github.com/TryUniCAD/Kit/pull/404) and the existing SDK assembly reader at `21dc9c50b83c8713c00c3e1d7131501294839edd`.
Resolve duplicate [nested mate definition keys](../Changes/Solidworks/Inspection/Assemblies/NestedMateOwners.md) only with unambiguous owner and occurrence evidence. Preserve errors and partial diagnostics for unresolved components. The integrated reader keeps part configuration names exact, including when part loading is deferred. A child-only case change must fail strict reading and omit unresolved mates in a partial read.
Exit requires strict and partial SDK reads, JSON reconstruction, review, CI and candidate evidence.
No native session is reserved. The writers in [#236](https://github.com/TryUniCAD/Kit/pull/236) and [#242](https://github.com/TryUniCAD/Kit/pull/242) and rotated mate decoding in [#261](https://github.com/TryUniCAD/Kit/pull/261) remain independent. This revision integrates the part configuration selection from [#984](https://github.com/TryUniCAD/Kit/pull/984). Native acceptance stays open.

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
[PR #612](https://github.com/TryUniCAD/Kit/pull/612) carries the [exact source revision](https://github.com/TryUniCAD/Kit/commit/63ec843c2bf21863d2111d6f783c6582a18e51de) of [PR #560](https://github.com/TryUniCAD/Kit/pull/560), which closed as superseded.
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
The [scoped review](https://github.com/TryUniCAD/Kit/pull/612#pullrequestreview-6552484526) and [queue checks](https://github.com/TryUniCAD/Kit/actions/runs/52631331369/job/162878702213) passed. The delivery merged at [`ef7614c84c`](https://github.com/TryUniCAD/Kit/commit/ef7614c84c901d04f6be8d4314deadd217ae04fc).
The [document-properties project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=320623460) remains In Progress pending the six missing controls.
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

### B04-SW2026-SOURCE-DISPLAY

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/981#pullrequestreview-6585150966) covered excerpts at `fb658118a086ab555c4038ea94e75940175ce8c6`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53177863663) passed at `10c704f22cd769cdf5bc894b8c015c2c61d0ef27`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/10c704f22cd769cdf5bc894b8c015c2c61d0ef27) is `10c704f22cd769cdf5bc894b8c015c2c61d0ef27`.
[Integration reports](../Changes/Solidworks/Inspection/Properties/SolidworksSourceDisplayPreferences.md#accepted-offline-delivery) record the exact limits. Offline display preferences only. All 53 selected Linux cases passed, covering display units and precision, circle reads, process conversion and refusal of conflicting precision. No new native or feature qualification.

[Task 365224652](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365224652)
belongs to `fyoz` with OpenAI Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d on
`codex/sw-display-units-01a2d14d`. Delivery is [PR #981](https://github.com/TryUniCAD/Kit/pull/981) ([project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365231206)).
The January 1 window covers source decimal precision and confirmed MMGS and IPS
system metadata on native part reads. It uses the existing display reader and
[paired evidence](../../re/solidworks/WriterResearch/ContentManager.md).
Exit required revision-bound public SDK reads, JSON round trips, independent
reopen codes and malformed property cases through the queue, plus review and CI.
No native session is reserved. The configuration table reader, PR #121 custom
units, output preference writing and document units family remain separate.
[Source display preferences](../Changes/Solidworks/Inspection/Properties/SolidworksSourceDisplayPreferences.md)

### B04-SW2026-SKETCH-ORIGIN

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/983#pullrequestreview-6585305124) covered excerpts at `db9c41d621e6fabb7cb79e0e378d6bf824d2ac46`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53181190650) passed at `a9d3e87b6c504fb1cee9b1967d1f78c5fef14843`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/a9d3e87b6c504fb1cee9b1967d1f78c5fef14843) is `a9d3e87b6c504fb1cee9b1967d1f78c5fef14843`.
[Integration reports](../Changes/Solidworks/Inspection/Model/SolidworksStandaloneOriginHistory.md#accepted-offline-delivery) record the exact limits. Offline rectangle origin history only. All 26 selected Linux cases passed, covering six existing P01 captures and conflicting history references in both geometry modes. No fresh native acceptance or feature qualification.

[Task 365240807](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365240807)
belongs to `fyoz` with OpenAI Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d on
`codex/sw-sketch-origin-01a2d14d`. Delivery is [PR #983](https://github.com/TryUniCAD/Kit/pull/983) ([project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365244155)).
The January 1 SDK window builds on [PR #764](https://github.com/TryUniCAD/Kit/pull/764)
and the [resolved Origin](../../re/solidworks/WriterResearch/ResolvedOrigin.md).
Preserve the system datum and the authored sketch's Origin reference as
separate timeline dependencies in qualified standalone rectangle histories.
Exit requires revision-bound reads of six P01 saves in both geometry modes,
JSON replay, contradictory inputs, review, CI and merge-group acceptance.
The profile state remains unclassified. No geometry, writer, feature-family
or native resource claim.
[Standalone rectangle history](../Changes/Solidworks/Inspection/Model/SolidworksStandaloneOriginHistory.md)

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

B02 requires admission of both independent P01–P04 source inventories before A06 can qualify graph comparisons.
The [automation register](../Reference/Research/AutomationSteps.md) from merged PR #158 tracks the [sealed P04 readback](../Reference/Research/AutomationSteps.md#a02d-pairedcutadmission) in [PR #943](https://github.com/TryUniCAD/Kit/pull/943).
A positive replay requires the original operator receipt, plan and measurements. Zero pairs qualify. Keep P05 reserved.
Use the [B01 baseline](#b01-version-and-file-type-baseline) for version decisions. B10 and B11 user evaluations remain open.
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
The [snapshot PR #375](https://github.com/TryUniCAD/Kit/pull/375) merged at `b48f5b98a135883905558f85b3d29efa2e3c4187`.
The [version baseline](#b01-version-and-file-type-baseline) resolves the choices left open by #375.
Exit: every roadmap family and directional route has an explicit status, source evidence or named gap, plus current-head CI and configured approval.
B12 retains native conversion acceptance.
See the [change entry](../Changes/Planning/SupportMatrix.md).

## B01-FormatVerification

Status is complete. `jdharcourt` owns this offline check on `feat/b01-adapter-report-20261228-74314c` from main `7034e58a5500b78d31d88c7cb1ba30f018397d9e`.
The runner is OpenAI. The agent is T3 Code Codex session `mcp:launch:524f92c391bbb5572ce935c5c7d9bfc2700e2202ff71d90def6c46e702c1792a`.
The 2026-12-28 assignment permits immediate work. No dated window or native resource is required.
The check depends on the [support matrix](../Reference/Operations/SupportMatrix.md) from [#375](https://github.com/TryUniCAD/Kit/pull/375), public registry and [installed format command](https://github.com/TryUniCAD/Kit/pull/376).
[PR #949](https://github.com/TryUniCAD/Kit/pull/949) opened against main at [`21704e4ad`](https://github.com/TryUniCAD/Kit/commit/21704e4adbf5da29a439df837a9ecaa7e594309f).
The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360419811) and delivery PR both list `jdharcourt` as assignee.

The exit requires agreement on identifiers, aliases, extensions and directions across the matrix, public discovery and installed CLI reports.
The complete suite must include the process check. Keep read-only aliases and all nine families' route limits explicit.
The version decisions follow below. This check changed no capture, decoding, semantics, writing or native qualification.

At `21704e4adbf5da29a439df837a9ecaa7e594309f`, all 16 installed CLI invocations passed.
The [conversion contract job](https://github.com/TryUniCAD/Kit/actions/runs/52370680610/job/161985869475) ran both new checks among 83 passing cases.
See the [verification record](../Changes/Commands/Discovery/FormatInventory.md#evidence-and-limits) for the read-only assembly result and collection evidence.
The project readback confirmed the owner, session, runner and verification evidence after access was restored.
At `cf9e3e0c5c57dfe05224c0ce829ae07430d5c8c3`, the [83 compatibility cases](https://github.com/TryUniCAD/Kit/actions/runs/52372764790/job/161993039160) passed again.
The [review budget fixture](https://github.com/TryUniCAD/Kit/actions/runs/52372764790/job/161993039189) previously assumed the [first planning task had a blocker](../Gotchas/Ci/Testing/PlanningBudgetFirstTask.md).
At `f220d0b1f09cc7fb4bb7679b9e330ee371477aa9`, the child followed all existing tasks and the [83 conversion contract cases](https://github.com/TryUniCAD/Kit/actions/runs/52373471856/job/161995484887) and [78 reviewer process cases](https://github.com/TryUniCAD/Kit/actions/runs/52373471856/job/161995484851) passed.
The integration rehearsal combined that revision with the tree accepted in [#950](https://github.com/TryUniCAD/Kit/pull/950) at `20099b7e385d24e0b98c42842a4283357ba4634e`.
Offline installs on Python 3.11.15 and 3.14.6 each returned the same 16 text and JSON reports, including the read-only assembly alias. All 81 route cells were unchanged.
At `7adb97603f8996bfc1e531382c6c4559bf119a97`, both discovery checks passed among [83 conversion contract cases](https://github.com/TryUniCAD/Kit/actions/runs/52639845735/job/162898722279).
Installed text and JSON reports matched the registry for five primary identifiers and two aliases. `solidworks.sldasm` remained read-only across both installs.
The [scoped review](https://github.com/TryUniCAD/Kit/pull/949#pullrequestreview-6553118180) approved excerpts from 15 of 27 files. [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52639960140/job/162899049500) passed.
[Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52641031980/job/162913065796) passed and [#949](https://github.com/TryUniCAD/Kit/pull/949) merged at `15119cb50c03ad31915fe803594a045e0974f023`.
The queue ran [CheckInventory](https://github.com/TryUniCAD/Kit/actions/runs/52641031980/job/162903270498) and [CheckMatrix](https://github.com/TryUniCAD/Kit/actions/runs/52641031980/job/162903270504). Both passed without reuse.
The project readback at 2026-12-30T00:19:36Z confirmed Done for this child with the same assignee, agent and runner. The nine roadmap families retain their existing route limits.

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

## B10-CliRecovery

Task `B10-CliRecovery` is complete. `jdharcourt` owns the bounded CLI change on `fix/b10-cli-destination-recovery-20261228-1928`.
OpenAI ran the implementation in Codex T3 session `mcp:launch:29f20c7284a30a2f77fa04ce6259dd4c0199a89fcbd105094357bcf065aa6398`.
OpenAI session `T3 Code Codex /root 01a2bdc9-7829-7ff2-82bb-496b76b4475d gpt-6.3-astra high` coordinated the handoff. The implementation session resumed responsibility for this PR and its queue checks.
The 2026-12-28 assignment permits immediate offline work. It needs no dated window or native resource.
[PR #950](https://github.com/TryUniCAD/Kit/pull/950) opened at `3a50ccfb5628e9ad790aec9d9cacf42c2cb8ab05` against `main` at `7034e58a5500b78d31d88c7cb1ba30f018397d9e`.

The scope covers recovery from an existing output, an unknown or ambiguous destination suffix and an unknown writer in `kit convert`.
It depends on registered writers, [format discovery](#b10-formatdiscovery-focused-cli-format-lookup) and the existing CLI compatibility suite.
The exit requires process evidence of unchanged error types, JSON structure, exit codes and file bytes, followed by a successful retry.
At `1d6ed6a2406886c87008e938acce990924973105`, [27 CLI cases and a separate ambiguity check](../Changes/Commands/Publication/ConversionDestinationRecovery.md#verification) passed on macOS with Python 3.14.6.
All 27 CLI cases passed again at `3855140f28db1472c5b1c7ed7f581a56a10382e7`. The [scoped review](https://github.com/TryUniCAD/Kit/pull/950#pullrequestreview-6535670261) approved that revision and [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52373536785/job/161995639565) passed.
The planning records include [#951](https://github.com/TryUniCAD/Kit/pull/951) and [#612](https://github.com/TryUniCAD/Kit/pull/612) from `main` at `ef7614c84c901d04f6be8d4314deadd217ae04fc`.
At `b782a2108e59c9dbe40ca0f223e85eeccbb38e39`, all 27 CLI process checks passed on macOS with Python 3.14.6. [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52634882173/job/162882106926) passed and the [scoped review](https://github.com/TryUniCAD/Kit/pull/950#pullrequestreview-6552787488) approved excerpts from 10 of 23 files.
The [suite report](https://github.com/TryUniCAD/Kit/actions/runs/52636056948/job/162888796880) verified 10,818 executed tests and 133 reused results. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52636056948/job/162895697944) passed on `20099b7e385d24e0b98c42842a4283357ba4634e`, which merged with the same tree as the reviewed revision.
B10 user evaluation, measured part work and native acceptance remain separate.

After access was restored, the [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360419176) moved from In Progress to In Review.
GitHub confirmed `jdharcourt` on both the item and PR and returned the session, runner, delivery and verification evidence.
The project item returned to In Progress for conflict resolution. After the merge, the owner confirmed Done for this child with the assignee, session, runner and evidence retained.

## B10-FirstConversion

Task `B10-FirstConversion` is complete. The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=363252205) records `jdharcourt` on `feat/b10-b11-user-evaluation-20261230-e64d`.
OpenAI runs `T3 Code Codex /root 01a2c846-a268-7322-92e4-ee1e4de41721`.
The 2026-12-30 assignment needs no scheduled window or native host.
The prerequisites are B10-CliRecovery, B01-FormatVerification, B11-FirstUseVerification.
[PR #970](https://github.com/TryUniCAD/Kit/pull/970) opened at `b9553a3fd56bc9a51509ab8e9ebf60365ca8b6da` against `main` at `207bb542e8fe79c9f66c5ed56ad8907f68bf7a31`.
GitHub confirmed `jdharcourt` as the delivery assignee. The child returned to In Progress for [CI repairs](../Changes/Guides/FirstConversionEvaluation.md#review-and-ci-repair) and then to In Review.
[PR #968](https://github.com/TryUniCAD/Kit/pull/968) merged at `f0e7479d621729df973d5152a059d78681606342`. The child returned to In Progress for integration and to In Review after checking `54ae7e65b1269dc1733e44e66287baf666a80651`.
The [first queue attempt](../Changes/Guides/FirstConversionEvaluation.md#queue-conflict) ended in a conflict with #969. The child returned to In Progress for integration and to In Review against `1bc10a1d1659dae3dc9984f2225153db6ee291ca`.

The exit covers installed discovery, model export, inspection and safe retry.
The [installed workflow](../Changes/Guides/FirstConversionEvaluation.md#installed-workflow) used product `6a4bdc643556bae4462dc7558ef0c9dec09db376`.
The Python 3.14.6 CLI exported the Kit cuboid and read back 22.6 mm.
The repaired product `22627f3a7a05c3a7911d182b8d7128aa2b62a36e` reproduced the same model and inspection bytes. Integration preserved its source and tests.
Both occupied paths refused replacement. New paths yielded identical model and report bytes.
Python 3.11.15 refused geometry validation before writing.
[Queue acceptance](../Changes/Guides/FirstConversionEvaluation.md#queue-acceptance) passed on `e862a22a00e3ad46b13ddb8ce0d442c33937195e`, which merged into main. The project records this child as Done.
The parent is blocked pending [first-use observations](FirstUseEvaluation.md). No participants or session notes were available on 2026-12-30. Native CAD acceptance remains separate.

## B10-MeasuredPartJson

The independent CLI scope covers the Kit JSON leg between two already measured, Kit-generated SOLIDWORKS part controls.
The tracked goal spans all 585 SOLIDWORKS catalogue entries. No entry gains qualification from this work.
B10 remains available for other CLI work. Existing catalogue owners, PR #121 and the research programme retain their scope.

- The offline CLI contact is `fyoz` (OpenAI, Codex session `01a2bd93-19dc-7a70-bf34-79c7f973e623`) on `codex/solidworks-interchange-01a2bd93`. [PR #940](https://github.com/TryUniCAD/Kit/pull/940) opened at [69093ea662](https://github.com/TryUniCAD/Kit/commit/69093ea662cdded7af61e593fd97884b4def527e) against `34b14ab2740bfb1e35557bac8d3d11f367a30e43`. PR assignment to `fyoz` was verified.
- On the opening revision, the [conversion contract preflight](https://github.com/TryUniCAD/Kit/actions/runs/52344261612/job/161895283756) and [collection](https://github.com/TryUniCAD/Kit/actions/runs/52344261612/job/161895283741) passed. [Python steering](https://github.com/TryUniCAD/Kit/actions/runs/52344261725/job/161895192511) required splitting the edit test. The next revision separates source preparation and retains all assertions. The native compatibility suite is a candidate gate.
- [Revision 74708b418b](https://github.com/TryUniCAD/Kit/commit/74708b418ba85f71cebe0ee3bef00731add7a278) passed [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52347364964/job/161905851233) and [scoped review](https://github.com/TryUniCAD/Kit/pull/940#pullrequestreview-6533956485). Source inspection then found ambiguous JSON records and missing Windows process selection. Follow-up verification covers complete wire preservation, receipt ambiguity and both CLI legs through the existing Windows platform roster. Remote source audit, merge-group execution and native acceptance are distinct.
- The work depends on the [cold readback guard](../Changes/Commands/Parts/SolidworksColdReadParity.md), the existing measured writer and exact source and destination receipts. It needs no new schedule, native host or controller lease.
- The exit requires process evidence for strict part import, archive-free JSON, independent reconstruction after source removal, exact measured output and refusal without destination changes. Capture, decoding, semantics, writing and native acceptance across the catalogue remain open.
- [PR #940](https://github.com/TryUniCAD/Kit/pull/940) merged at [d8feb8edf3](https://github.com/TryUniCAD/Kit/commit/d8feb8edf3b923258895c010bc3280dd974adf25). The [project](https://github.com/orgs/TryUniCAD/projects/1) records the CLI task in Verification, assigned to `fyoz`. Catalogue and native qualification remain open.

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

## B11-FirstUseVerification

Task `B11-FirstUseVerification` is complete. The owner is `jdharcourt` on `feat/b11-installed-first-use-20261228-68d13714`.
The runner is OpenAI, T3 Code Codex session `mcp:launch:1ddfb731f2ae46910f9258eab89c926ea592adf17fca0e38ef78a407bf1623ea`.
The installed package check depends on [PR #377](https://github.com/TryUniCAD/Kit/pull/377), merged at `18b41b98c96fd123a11d1ae0d1cda29b9d9746ed`, and the existing SDK and CLI.
On 2026-12-28, the 145 open PRs showed no competing first-use check against main `7034e58a5500b78d31d88c7cb1ba30f018397d9e`.
The user authorized this unscheduled child on 2026-12-28. It needs no native resource.
[PR #951](https://github.com/TryUniCAD/Kit/pull/951) opened from [2b9b026d9b](https://github.com/TryUniCAD/Kit/commit/2b9b026d9b46656a8a868102941f3a82f9afcc54) against that main revision.

The exit requires the installed public import, console command, Kit JSON operation and independent readback outside the checkout.
At `2b9b026d9b46656a8a868102941f3a82f9afcc54`, 11 focused checks passed on each of Python 3.11.15 and 3.14.6 on macOS.
The [verification record](../Changes/Guides/InstalledFirstUse.md) covers the guide corrections and the 25 mm length read back through the installed SDK and CLI.
[PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52371884139/job/161989922203) and the [scoped review](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6535627184) passed on that opening revision.
Later revisions require fresh CI and review. Merge-group acceptance is separate.
Representative-user, narrow-view and accessibility evaluation remain open. No native CAD acceptance is claimed.
The queue repair integrated [main at ee8f304e29](https://github.com/TryUniCAD/Kit/commit/ee8f304e29e6ce2247515595f522b4470f054c26) and regenerated the planning views.
At `bc5ffcccd02b5f73601d262998d6f1fb9446ed3d`, all 11 focused checks passed again on each interpreter, alongside [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52378681902/job/162013242706) and [scoped approval](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6536078293).
The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360501762) readback at 2026-12-28T22:19:16Z confirmed In Progress, assignee `jdharcourt`, the session and runner above, delivery and queue evidence.
Two candidates stalled while fetching NLTK and another timed out during repository checkout.
The [dependency repair](../Changes/Ci/Dependencies/PinnedNltkArchive.md) at `13ac7f68fe42fbb0c95c706994dd21a4f3d19f0c` passed all 11 checks on both Python versions, [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52460986635/job/162289554430) and [scoped review](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6540778617).
The [project readback](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360501762) at 2026-12-29T06:06:35Z recorded the matching candidate `6a728aec87`.
[Linux shard 7](https://github.com/TryUniCAD/Kit/actions/runs/52461508298/job/162291872516) passed `CheckFirstUse` on that candidate in 10.936 seconds. The [report](https://github.com/TryUniCAD/Kit/actions/runs/52461508298/artifacts/18119408175) has SHA-256 `28f54d83a71fd23abfb817825caafa3eaf43bfd6df66bcd932998aa26b48356a`.
[Shard 12](https://github.com/TryUniCAD/Kit/actions/runs/52461508298/job/162291872490) timed out during checkout before environment setup, repeating the earlier checkout failure on shard 14.
The [checkout retry](../Changes/Ci/Testing/ShardCheckoutRetry.md) at `bafad4f74ef4f78956a3188e0bf88e1811b7c584` passed [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52613036172/job/162807952978) and [scoped review](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6551392256).
All 44 Linux shards checked out candidate `a46578e443` on their first attempt. [Shard 22](https://github.com/TryUniCAD/Kit/actions/runs/52614804994/job/162814897584) passed `CheckFirstUse` in 18.353 seconds. Its [report](https://github.com/TryUniCAD/Kit/actions/runs/52614804994/artifacts/18185535160) has SHA-256 `5f13447efe9b6f865b5ec605a8ad01f38552af87ab9df4a34d90f9cbbdee4bf8`.
[Shard 20](https://github.com/TryUniCAD/Kit/actions/runs/52614804994/job/162814897338) failed during advice waiter cleanup. The [cleanup repair](../Changes/Research/Advice/AdvicePollCleanup.md) at `6cf202fa557ae1d4841290712f4ce0477397fdd2` passed all 12 focused checks on each interpreter.
The [path check](https://github.com/TryUniCAD/Kit/actions/runs/52619071143/job/162828614523) passed at `5eca3c939f` after the note moved to the runtime folder.
The [review](https://github.com/TryUniCAD/Kit/actions/runs/52619180542/job/162829200367) stopped when [#960 merged](https://github.com/TryUniCAD/Kit/commit/6368fb8249b00bf30d5e8324dbed0e0de24b6351).

At `decbc6dba18dc9d3f49cd198a6e7e84ec8026795`, all 12 offline checks passed on each of Python 3.11.15 and 3.14.6 on macOS.
Both Python versions produced the same 1,748-byte file outside the checkout. The installed SDK and CLI both read `Width 25.0 mm`. CLI inspection left the file unchanged.
The [scoped review](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6551892959) approved excerpts from 27 of 42 files with a score of 5/5. [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52620757968/job/162834417237) passed.
All 10 merge-group workflows passed, including [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/job/162850304856). The [suite report](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/job/162842233985) recorded 10,941 executed tests.
On Linux with Python 3.14.7, [`CheckFirstUse`](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/job/162839389990) passed. The [shard report](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/artifacts/18188365876) has SHA-256 `38e94960c00dc6e1e5eb77c93cc596cc4b8c653cc3e79a90594a49876a0cc61b`.
[`CheckAdvicePoll`](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/job/162839390104) also passed. Its [shard report](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/artifacts/18186898179) records the cleanup check.
The reviewed tree merged at [`94d88da833`](https://github.com/TryUniCAD/Kit/commit/94d88da8335b1183b82334c01ce1ef45e070ba42) on 2026-12-29 at 22:16:24 UTC.
At 22:21:41 UTC the [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360501762) showed Done and `complete` with the same assignee, session and runner.
Only the installed first-use check is complete. B11 remains active for representative-user, narrow-view and accessibility evaluation. Native CAD acceptance remains open.

## B11-GuideEvaluation

Task `B11-GuideEvaluation` is complete. The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=363252276) records `jdharcourt` on `feat/b10-b11-user-evaluation-20261230-e64d`.
OpenAI runs `T3 Code Codex /root 01a2c846-a268-7322-92e4-ee1e4de41721`.
The 2026-12-30 assignment needs no scheduled window or native host.
The prerequisites are B11-FirstUseVerification, B10-CliRecovery.
[PR #970](https://github.com/TryUniCAD/Kit/pull/970) opened at `b9553a3fd56bc9a51509ab8e9ebf60365ca8b6da` against `main` at `207bb542e8fe79c9f66c5ed56ad8907f68bf7a31`.
GitHub confirmed `jdharcourt` as the delivery assignee. The child returned to In Progress for [CI repairs](../Changes/Guides/FirstConversionEvaluation.md#review-and-ci-repair) and then to In Review.
[PR #968](https://github.com/TryUniCAD/Kit/pull/968) merged at `f0e7479d621729df973d5152a059d78681606342`. The child returned to In Progress for integration and to In Review after checking `54ae7e65b1269dc1733e44e66287baf666a80651`.
The [first queue attempt](../Changes/Guides/FirstConversionEvaluation.md#queue-conflict) ended in a conflict with #969. The child returned to In Progress for integration and to In Review against `1bc10a1d1659dae3dc9984f2225153db6ee291ca`.

The exit covers the first-use commands, rendered navigation, narrow layouts, keyboard access and a [reader evaluation procedure](FirstUseEvaluation.md).
The [rendered review](../Changes/Guides/FirstConversionEvaluation.md#rendered-review) compared `207bb542e8fe79c9f66c5ed56ad8907f68bf7a31` and `ccddac5ebebf5b54131dc78d0e5157baa5831bfa`.
All 280 links on 18 revised pages received visible keyboard focus at each width. The selected scan reported no remaining findings.
The [integrated guide](../Tasks/SelectFormat.md) added two support matrix links. All 282 links passed the same checks at both widths.
This offline review excludes hosted rendering, screen-reader verification and standards certification.
[Queue acceptance](../Changes/Guides/FirstConversionEvaluation.md#queue-acceptance) passed on `e862a22a00e3ad46b13ddb8ce0d442c33937195e`, which merged into main. The project records this child as Done.
The parent is blocked pending [first-use observations](FirstUseEvaluation.md). No participants or session notes were available on 2026-12-30. Native CAD acceptance remains separate.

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

## Fusion ACT record extents

The [B08-FusionActExtent register](../../re/Fusion/ActExtent/Register.json) assigns the offline storage comparison to jdharcourt.
[PR #956](https://github.com/TryUniCAD/Kit/pull/956) merged at [`b146317d21`](https://github.com/TryUniCAD/Kit/commit/b146317d21ebbd10c0bca80cf0bc54dc9198f9b3) after [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52647067010/job/162935629560).
The [bounded replay](../../re/Fusion/ActExtent/Evidence/Verification.json) records the exact implementation revision and outstanding owner refusals.
The [delivery observations](../../re/Fusion/ActExtent/Forge.json) separate this work from the reader stack and A05c qualification.
The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360423106) tracks the comparison.
Strict refusals and native acceptance requirements remain in effect.

## B01 version and file type baseline

Task B01 is complete for the version and file type definition. The owner is `jdharcourt` on `feat/b01-version-scope-207bb54` from main `207bb542e8fe79c9f66c5ed56ad8907f68bf7a31`.
OpenAI runs `T3 Code Codex 01a2c845-2552-7c10-9c29-ae369baeaa69`. The 2026-12-30 request needs no dated window or native resource.
[PR #968](https://github.com/TryUniCAD/Kit/pull/968) merged into main at [`f0e7479d6`](https://github.com/TryUniCAD/Kit/commit/f0e7479d621729df973d5152a059d78681606342). The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=320614759) tracks B01.
The baseline depends on merged #375 and #949, the production contracts and the current delivery inventory.
The [version table](https://github.com/TryUniCAD/Kit/blob/57fb5bfacfe0bd1b2afde03eaeeb7d49afc385a1/Documentation/Reference/Operations/SupportMatrix.md#vendor-versions-and-file-types) at `57fb5bfacfe0bd1b2afde03eaeeb7d49afc385a1` covers all nine families, registered extensions and feature limits.
The rendered matrix agrees with the SDK inventory on 56 unsupported routes. The other cells record 22 unverified routes, two bounded reconstructions and one neutral contract.
The unchanged main generator reproduced all 19 planning views byte for byte on main and the opening revision.
The [change entry](../Changes/Planning/VendorVersionScope.md) identifies the evidence and gaps.
This exit covers the definition only. PR approval and queue acceptance remain separate. B09 retains adapter work and B12 retains native acceptance.

## Fusion ACT storage and historical mirror fields

The [B08-FusionActMirror register](../../re/Fusion/ActMirror/Register.json) assigns the offline investigation to jdharcourt in [PR #969](https://github.com/TryUniCAD/Kit/pull/969).
The work uses the merged ACT comparison and mirror reader. It reserves no native host.
[PR #515](https://github.com/TryUniCAD/Kit/pull/515) merged at [`1abb72017c`](https://github.com/TryUniCAD/Kit/commit/1abb72017cf192a5ce3bd1f97e6e63176e158bc9).
At `3b4ffe33e6e7ef702d615deecbc49dfb51eb8fd1`, two [offline runs](../Changes/Fusion/Records/FusionActMirror.md) agreed on 140 archives.
The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=363248333) tracks ten resolved record owners and five historical layouts.
The strict gate remains unchanged. Native host timeouts prevent new checks of the four edited saves.
The residual values and general migration rules remain open.

## B08-MeasuredDocumentWrite

Status is complete for this bounded offline task. [Scoped approval](https://github.com/TryUniCAD/Kit/pull/982#pullrequestreview-6585013009) covered excerpts at `0c8920213e4d6c11b366ca48c5170636bd7cbd4d`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53175037779) passed at `e237ad73f452c20a951e46400826ba796c4fb4e2`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/e237ad73f452c20a951e46400826ba796c4fb4e2) is `e237ad73f452c20a951e46400826ba796c4fb4e2`.
[Integration reports](../Changes/Solidworks/Construction/MeasuredDocumentWrites.md#accepted-offline-delivery) record the exact limits. Offline typed document writing only. All 12 Windows SDK cases passed. Baseline and HeldOut document_restored and sdk_restored matched the edited and original digests. All 11 selected Linux cases passed, including both writer isolation checks. Linux refused the edit sources on its compressor. No new SOLIDWORKS session or family qualification.

[Task 365233860](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365233860)
belongs to `fyoz` with OpenAI Codex 01a2d14d-3b53-71e1-959b-f62637d4a95d on
`codex/sw-document-write-01a2d14d`. Delivery is [PR #982](https://github.com/TryUniCAD/Kit/pull/982) ([project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365238725)).
The January 1 SDK window builds on [PR #979](https://github.com/TryUniCAD/Kit/pull/979)
originally at `48aef04cf086f45051594d7092136eb94a90d110` and updated to `b5806aaab225ac8e9b554fc36834462cebb6abf4`.
The integration now uses [the accepted main revision](https://github.com/TryUniCAD/Kit/commit/058a15ec8cf807b4b1f05c59644353968f112592).
The [qualified adapter selection](../Gotchas/Conversion/Runtime/QualifiedSdkAdapterSelection.md) also applies to direct writes.
Head `9e7f10de37b05d49c5d7cc9752e95ee0491c3b2d` failed the [writer audit](../Gotchas/Conversion/Runtime/OrdinaryWriterImports.md) on candidate `a1b20930e345ef9fe91e47e12abd5744e0f8f742`. The first repair required fresh acceptance.
The [next candidate](https://github.com/TryUniCAD/Kit/actions/runs/53173311755/job/164660691365) at `6a51ef81d72119a136e066021bdad2c9b26690e2` passed both ordinary paths at head `00822c29549d6b3e7d49a13fe010abe65639eaba`. Native readback still opened the selector. The new revision loads the complete route at SDK initialization.
This child covers `write_document` with an existing
typed measured part or a complete native read, using the same measurement
and regeneration boundaries. Exit requires paired edit and restore digests,
archive-free export and intact targets on refusal in the public SDK,
revision-bound queue observations, review and CI. No native lease is requested.
CLI verification, raw JSON admission and catalogue work remain separate.
[Typed measured document writes](../Changes/Solidworks/Construction/MeasuredDocumentWrites.md)

## B08-MeasuredPartSdk

Status is complete for offline SDK file conversion only. [Scoped review](https://github.com/TryUniCAD/Kit/pull/979#pullrequestreview-6584674753) approved `2f75732dad4c85294ce0c832d3d782c502cede64`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53167758396) passed on `058a15ec8cf807b4b1f05c59644353968f112592`. The squash merge on main at [`058a15ec8cf807b4b1f05c59644353968f112592`](https://github.com/TryUniCAD/Kit/commit/058a15ec8cf807b4b1f05c59644353968f112592) has the same tree.
The [accepted reports](../Changes/Solidworks/Construction/MeasuredPartSdk.md#accepted-sdk-file-conversion) confirm both Windows edit and restore pairs. Linux refused both source hashes. Native qualification remains open.

The offline follow-up to [B10-MeasuredPartJson](#b10-measuredpartjson) concerns the public Python `convert` entry point.
The delivery contact is `fyoz` with OpenAI Codex session `01a2d14d-3b53-71e1-959b-f62637d4a95d` on `codex/sw-interchange-01a2d14d`.
[PR #979](https://github.com/TryUniCAD/Kit/pull/979) is assigned to `fyoz` and opened at [9c27269a80](https://github.com/TryUniCAD/Kit/commit/9c27269a80681ce073097d53b239735b7c865b0b) against [21dc9c50b8](https://github.com/TryUniCAD/Kit/tree/21dc9c50b83c8713c00c3e1d7131501294839edd).
[Opening CI](https://github.com/TryUniCAD/Kit/pull/979/checks?sha=9c27269a80681ce073097d53b239735b7c865b0b) identified Python steering violations and an oversized planning input.
At [db65e6f5ad](https://github.com/TryUniCAD/Kit/commit/db65e6f5ad0d4d1ae3507f0ad15725cff152da5a), [steering](https://github.com/TryUniCAD/Kit/actions/runs/53143171053/job/164565323078) and [review compatibility](https://github.com/TryUniCAD/Kit/actions/runs/53143171157/job/164565371318) passed.
The [scoped approval](https://github.com/TryUniCAD/Kit/pull/979#pullrequestreview-6583514880) covers that revision only.
The [Windows runtime observations](../Gotchas/Conversion/Solidworks/Archive/WindowsPythonCompressor.md) identify compressor variants. At this checkpoint candidate execution and native acceptance were still outstanding.
The prerequisites are [#940](https://github.com/TryUniCAD/Kit/pull/940), the registered part writer and trusted measurements for each exact output.
The exit requires archive-free export, reconstruction after source removal, exact measured output and refusal without destination changes through the public SDK.
The CLI edit evidence in [#941](https://github.com/TryUniCAD/Kit/pull/941) and additional generated families in [#976](https://github.com/TryUniCAD/Kit/pull/976) remain separate.

On 2027-01-01 the first project query returned `INSUFFICIENT_SCOPES`. After authorization GitHub confirmed write access.
The [SDK task](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365210660) and [PR](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=365210857) record the assignee, agent, runner and evidence.
At [41293292b8](https://github.com/TryUniCAD/Kit/commit/41293292b8d54f0cc420df427e1f6755b7b1a4e3), [PR CI](https://github.com/TryUniCAD/Kit/actions/runs/53144177208) passed and [scoped review](https://github.com/TryUniCAD/Kit/pull/979#pullrequestreview-6583556913) approved the assessed excerpts.
Candidate `1c01cc9d9531b7ef14c40970a6a1c3305b9f27a0` for `48aef04cf086f45051594d7092136eb94a90d110`
reported both `sdk_restored` results with exact edit and restore digests on Windows.
The [verification record](../Changes/Solidworks/Construction/MeasuredPartSdk.md#scope-and-evidence) links both reports.
[API structure](https://github.com/TryUniCAD/Kit/actions/runs/53163386635/job/164629336150) failed on a direct adapter import.
The qualified conversion layer now owns adapter selection. This repair required a fresh candidate.
The [next candidate](https://github.com/TryUniCAD/Kit/actions/runs/53166087987) at `d4b9d668936316164f593589b5a006dbb9bcdb86`
for `b5806aaab225ac8e9b554fc36834462cebb6abf4` passed [the API boundary](https://github.com/TryUniCAD/Kit/actions/runs/53166087987/artifacts/18412641318).
It failed [planning source coverage](../Gotchas/Ci/Testing/PlanningReviewCombinedInputs.md). The revision compacts planning records without changing their values. Queue verification followed on the next candidate.
This independent integration uses existing measurements. It reserves no catalogue feature, schedule or native host.
The January 1 live project read found 585 SOLIDWORKS scopes. None had explicit Complete or Verified status.
The [scheduled tracker](https://github.com/TryUniCAD/Kit/actions/runs/53107804588) failed separately and still displays [December 28](https://github.com/TryUniCAD/Kit/blob/a9f7b9fb1968415ed1bb8872f735cc4a94c55079/Progress.json).
Full capture, decode, semantics, writing and native acceptance remain open.
