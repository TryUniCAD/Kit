# Conversion SDK completion roadmap

Kit has working SDK infrastructure and qualified format subsets.
It does not yet provide complete editable conversion across its intended CAD families.
The next product milestone is a measured, editable SOLIDWORKS ↔ Fusion conversion through the public SDK.

Use the [conversion backlog](Documentation/Maintenance/ConversionBacklog.md) for task IDs, ownership, dependencies, open PRs and completion evidence.

Use [repository planning](Documentation/Planning/README.md) for the scheduled scope
board, dependency Gantt, complete recorded feature inventory and agent claims.
Forecast investigation windows do not replace the acceptance criteria below.
That register is the entry point for available work.
The merged [PR #158](https://github.com/TryUniCAD/Kit/pull/158) superseded PR #94.
Use the [automation register](Documentation/Reference/Research/AutomationSteps.md) and check live ownership before starting work.

## Current position

This snapshot covers [main at 207bb542e8](https://github.com/TryUniCAD/Kit/tree/207bb542e8fe79c9f66c5ed56ad8907f68bf7a31) on 2026-12-30.
The [support matrix](Documentation/Reference/Operations/SupportMatrix.md) defines [file types and versions](Documentation/Reference/Operations/SupportMatrix.md#vendor-versions-and-file-types) for all nine families.
Use the input and output limits before selecting a direction. A qualification target alone grants no compatibility promise.
Open PR work is listed separately in the backlog.
The previous 22/100 estimate is retired because it counted historical capabilities that no longer describe the production adapter.
No replacement percentage is claimed without a complete acceptance matrix.

| Family                  | Production position at this revision                                                                                                      | Remaining product requirement                                                                       |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| SOLIDWORKS              | Part and assembly reader with [derived solids for exact generated conic bosses](Documentation/Changes/Solidworks/Inspection/Model/SolidworksGeneratedConicSolids.md), [sized and chamfered blocks](Documentation/Changes/Solidworks/Inspection/Model/SolidworksGeneratedBlockSolids.md), [quarter-arc sweeps](Documentation/Changes/Solidworks/Inspection/Model/SolidworksGeneratedSweepSolid.md), [selected through cuts](Documentation/Changes/Solidworks/Inspection/Model/SolidworksGeneratedCutSolids.md) and [inward open shells](Documentation/Changes/Solidworks/Inspection/Model/SolidworksGeneratedShellSolid.md). Bounded part writing requires matching offline measurements. | Broader generative writing, semantic reads and qualified editable routes.                           |
| Fusion                  | Public reader and writer for qualified parameter, circle, rectangle, cylinder, cuboid and frustum graphs.                                 | General portable feature graphs, broader schemas, configurations and qualified cross-format routes. |
| FreeCAD                 | Archive reader and writer with geometry, feature and assembly paths.                                                                      | Per-version semantic coverage and measured acceptance for each claimed conversion direction.        |
| CATIA V5                | Part/product adapter with bounded native interpretation and preservation paths.                                                           | Complete geometry, parametric history and independently measured native conversion.                 |
| NX                      | No production adapter on this main revision. Historical PR #115 is closed without merge.                                                  | Qualified semantic reads and independent editable writing.                                          |
| Creo                    | No production adapter on this main revision. Historical PR #117 is closed without merge.                                                  | Qualified semantic reads and independent editable writing.                                          |
| Rhino                   | No production adapter on this main revision.                                                                                              | Rhino 8 model reader, writer and target acceptance.                                                 |
| AutoCAD                 | No standalone production adapter on this main revision. Fusion drawing codecs are a separate bounded path.                                | DWG drawing model and qualified standalone routes.                                                  |
| Kit JSON and shared SDK | Neutral model, serialization, discovery, conversion API, CLI and packaging exist.                                                         | Complete route evidence, operational hardening, user evaluation and release qualification.          |

The bounded [Fusion offset-start reader](Documentation/Changes/Fusion/Readers/FusionOffsetStartReader.md) extends strict SDK and CLI inspection to untapered XY circular two-sided NewBody extrusions with signed start placement.
Its five owned parameter roles and saved solid must agree with the existing native identity and geometry proofs.
The document remains read-only; native writing and editable target acceptance retain their existing gates.

Registration, same-format reconstruction and retained native bytes do not establish cross-format editability.
See [format selection](Documentation/Tasks/SelectFormat.md) and the [Fusion public contract](Documentation/Changes/Fusion/Adapter/FusionPublicAdapter.md).
The [measured SOLIDWORKS part requirements](Documentation/Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md) define the writer's supported geometry and measurement gate.
[Measured Kit JSON interchange](Documentation/Changes/Commands/Parts/SolidworksMeasuredJson.md) uses that gate for eligible Kit-generated sources and native destinations. Broader vendor-authored part and assembly interchange remains open.
The [Python SDK route](Documentation/Changes/Solidworks/Construction/MeasuredPartSdk.md) uses the same exact measurements for the existing part profile.
The [generated part SDK](Documentation/Changes/Commands/Parts/SolidworksGeneratedPartSdk.md) applies the same gate to file and typed conversions with edits to independent driving dimensions. This adds no native measurements.
The [classic compression option](Documentation/Changes/Solidworks/Construction/SolidworksClassicDeflate.md) targets byte reproducibility across Python runtimes while retaining the exact measurement requirement.

[PR #397](https://github.com/TryUniCAD/Kit/pull/397) adds bounded reversed cold-part reading and generative candidate preparation.
Reversed native publication still requires independent application measurements.
The subsequent measured cold-part CLI parity fix reaches the already-qualified SDK route for exact regenerated source/output pairs; it adds no new native qualification.
Fusion independent-side geometry comparisons remain separate from complete strict projection and writer acceptance.
The subsequent independent draft reader adds bounded strict SDK/CLI inspection after full live/snapshot and parameter validation.
Its source-qualified principal XZ extension preserves measured world placement and the separate local sketch sheet.
Its read-only output remains outside native writer and cross-format acceptance.
The circular top-rim fillet extension adds strict SDK/CLI source inspection, explicit radius/weight/edge bindings and exact analytic geometry; native fillet output and target acceptance remain unqualified.
These merged readers leave M2 and full editable conversion open.

## Destination

A fully functional release covers all nine CAD families above through one documented public SDK and CLI.
Every claimed input type, vendor version, feature family and conversion direction has explicit scope and acceptance evidence.
The release matrix must identify unsupported combinations before a conversion starts.
An unsupported route remains unfinished roadmap work and fails explicitly at runtime.

Each supported route must meet every [CAD success criterion](Documentation/Reference/Operations/CadSuccessCriteria.md).
Conversion uses no CAD runtime or donor data.
It preserves geometry, editable history, sketches, dimensions, constraints, expressions, materials and applicable assembly, configuration and drawing semantics.
Target applications must open, rebuild and measure the output correctly.
Independent driving edits, restoration, save and fresh-process reopen must pass on held-out inputs.
Source and target controls must bracket the measurements.

The release also needs reproducible installation, bounded resource use, secure file handling and clear failure reports.
Documentation and CLI tasks must be evaluated by their intended users.
Completion concerns a published version matrix, not every future vendor release.
B01 defines the baseline. Each extension must preserve all required source information.

## Ordered milestones

| Milestone                                 | Work and dependencies                                                                                                | Evidence required to finish                                                                                                               |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| M0: establish the baseline                | B01 records file types, versions, features, fixtures and directional routes. Maintain this roadmap and PR ownership. | Every family and intended route has a supported, unsupported or unverified entry with evidence and an owner.                              |
| M1: qualify the first paired designs      | B02 qualifies the paired designs using independent source evidence in the automation register.                       | Qualified initial sketches, bosses and cuts preserve every required relation. Reserved holdouts remain independent.                       |
| M2: deliver the first editable conversion | B03–B05 compare graphs, prove field rules, build portable writers and validate both directions.                      | SOLIDWORKS → neutral → Fusion and Fusion → neutral → SOLIDWORKS pass the public SDK and all applicable CAD criteria.                      |
| M3: cover ordinary part histories         | B06 expands sketches, references, operations, geometry and historical schemas. Integrate B08's existing format work. | Each feature/version extension has held-out, editable target acceptance. No required native semantics remain opaque on a supported route. |
| M4: cover complete documents              | B07 adds assemblies, mates, configurations, external references and drawings.                                        | Component resolution, placements, constraints, variants, dimensions and model links survive conversion and edits.                         |
| M5: complete all intended families        | B09 extends qualified readers and writers to every family. B12 closes the directional route matrix.                  | Every promised route and version passes full preservation and independent target acceptance, including failure cases.                     |
| M6: qualify the release                   | B10, B11, B13 and B14 complete user evaluation, packaging, security and operational evidence.                        | Published support matrix, reproducible release, passing required CI/reviews and merge-group acceptance.                                   |

M0 and user-facing improvements can proceed alongside the conversion critical path.
Each broader format can advance when its own prerequisites are available.
M5 still depends on complete-document acceptance for every promised route.
Do not delay narrow qualified releases until every family is complete.
Label each release with its actual supported matrix and remaining roadmap gaps.

## Delivery progress

The [B01 baseline](Documentation/Maintenance/ConversionBacklog.md#b01-version-and-file-type-baseline) defines the scope of M0. The other 13 backlog items remain open.
On 2026-12-28, four had active deliveries (B01, B08, B10 and B11). Missing evidence blocked three (B02–B04).
Seven were planned (B05–B07, B09 and B12–B14).

### Implementation and evidence on 2026-12-28

These results apply to the linked revisions. The production table above describes the stated main revision.

| Task and delivery                                                                                                                                                     | Verified result                                                                                                                                                                                                                                                                                                 | Remaining work                                                                                                                                                           |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| M0 · B01 · [#949](https://github.com/TryUniCAD/Kit/pull/949)                                                                                                          | [Format discovery](https://github.com/TryUniCAD/Kit/blob/f220d0b1f09cc7fb4bb7679b9e330ee371477aa9/Documentation/Changes/Commands/Discovery/FormatInventory.md) reports SOLIDWORKS assemblies as read-only. The checks covered nine families, 81 route entries and 16 installed CLI invocations.                 | B12 still needs measured results for each direction and version pair.                                                                                                    |
| M1 · B02 · [#943](https://github.com/TryUniCAD/Kit/pull/943)                                                                                                          | The [P04 preflight](Documentation/Reference/Research/AutomationSteps.md#a02d-pairedcutadmission) checks 11 cuts against both archive sets. All eight [P04 process cases](https://github.com/TryUniCAD/Kit/actions/runs/52360068556) passed.                                                                     | Replay the original sealed receipt with its plan and measurements. Zero pairs qualify.                                                                                   |
| M3 · B08 · [#508](https://github.com/TryUniCAD/Kit/pull/508)                                                                                                          | Body tracking and 19 restored form records reached main at [`2d869bc6f9`](https://github.com/TryUniCAD/Kit/commit/2d869bc6f9a48cca51cf51a97aa38c8068ec4ba6).                                                                                                                                                    | Check independent controls beyond the exposed Move edit.                                                                                                                 |
| M3 · B08 · [#510](https://github.com/TryUniCAD/Kit/pull/510), [#513](https://github.com/TryUniCAD/Kit/pull/513) and [#515](https://github.com/TryUniCAD/Kit/pull/515) | The [offset, blind hole and body mirror readers](Documentation/Maintenance/ConversionBacklog.md#fusion-reader-delivery) passed 219 cases. The [714-file census](Documentation/Changes/Ci/Testing/Refusals/MirrorSchemaDiagnostics.md#verification) retained 22 strict reads, 675 partial reads and 17 refusals. | Test unused controls. Writing and native editing remain open.                                                                                                            |
| M3 · B08 · [#956](https://github.com/TryUniCAD/Kit/pull/956)                                                                                                          | Two [ACT runs](https://github.com/TryUniCAD/Kit/blob/ec8787ef6c080695b02903cbfdf74b3c369cd324/re/Fusion/ActExtent/Evidence/Verification.json) matched across 37 archives, 445 records and 183 revision maps. All 21 eligible comparisons and six reserved predictions matched.                                  | Resolve ten record owners and explain 12 bytes across six archives. Strict reads accepted 16 files and rejected 21.                                                      |
| M6 · B10 · [#950](https://github.com/TryUniCAD/Kit/pull/950)                                                                                                          | [27 CLI cases](https://github.com/TryUniCAD/Kit/blob/3855140f28db1472c5b1c7ed7f581a56a10382e7/Documentation/Changes/Commands/Publication/ConversionDestinationRecovery.md#verification) passed. Recovery checks preserved the source and existing destination before a successful retry.                        | Observe representative users recovering from conversion errors. Keep [measured part work](Documentation/Maintenance/ConversionBacklog.md#b10-measuredpartjson) separate. |
| M6 · B11 · [#951](https://github.com/TryUniCAD/Kit/pull/951)                                                                                                          | All 11 installed-wheel, API and CLI checks passed on both Python 3.11.15 and 3.14.6 at [`bc5ffcccd0`](https://github.com/TryUniCAD/Kit/commit/bc5ffcccd02b5f73601d262998d6f1fb9446ed3d). The example preserved a 25 mm width.                                                                                   | Evaluate first use with representative users. Check narrow screens and accessibility.                                                                                    |

The [B11 review](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6536078293) approved the assessed changes at 5/5. The planning views matched their sources. The reviewed revision and [queue candidate `161b974e9f`](https://github.com/TryUniCAD/Kit/commit/161b974e9f6624f0b2aacd1bb840b1c4c0bbf712) had identical files. On that candidate, [dependency installation timed out](https://github.com/TryUniCAD/Kit/actions/runs/52381640472/job/162023531178) before the compatibility tests started.

The [Windows assembly replay](https://github.com/TryUniCAD/Kit/actions/runs/52374639482/job/161999539740) on [candidate `041b73c9c`](https://github.com/TryUniCAD/Kit/commit/041b73c9cd25b5c501789b8cff430aeb8cb02e63) passed in 217.79 seconds under the original 300-second limit.
The check verified 61 linked documents and 772 mates. [A14b](Documentation/Reference/Research/AutomationSteps.md#a14b-pinnedassemblyreplay) records this separate compatibility result.
Assembly writing and native conversion acceptance remain open.

### Integration on 2026-12-28

At 20:16 UTC, #508 was on main. The blind hole from #513 had merged into #510 at [`a3f1cbf674`](https://github.com/TryUniCAD/Kit/commit/a3f1cbf6740d7a7a96a187d9982ea150870ff733).
The queue was testing #943 and #510. The following entries (#951, #950 and #949) conflicted with the combined planning changes.
#515 depended on #510. #956 had code approval and awaited checks. See each linked PR for subsequent merges.

The [paired cut checks](https://github.com/TryUniCAD/Kit/commit/041b73c9cd25b5c501789b8cff430aeb8cb02e63) and [Fusion offset and hole readers](https://github.com/TryUniCAD/Kit/commit/ee8f304e29e6ce2247515595f522b4470f054c26) subsequently merged. #515 now targets main.

### Integration on 2026-12-29

After the [dependency repair](https://github.com/TryUniCAD/Kit/commit/13ac7f68fe42fbb0c95c706994dd21a4f3d19f0c), all 11 B11 checks passed again on each Python version, including the 25 mm readback.
The [scoped review](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6540778617) approved the repair at 5/5.
The [queue candidate](https://github.com/TryUniCAD/Kit/commit/6a728aec8767c6dfc36de084606daa34ce85c7ee) matched the tested files. Its [installed-wheel check](https://github.com/TryUniCAD/Kit/actions/runs/52461508298/job/162291872516) passed on Linux.
A [different shard](https://github.com/TryUniCAD/Kit/actions/runs/52461508298/job/162291872490) timed out while fetching the repository, so the candidate failed acceptance.

After the [checkout repair](https://github.com/TryUniCAD/Kit/commit/bafad4f74ef4f78956a3188e0bf88e1811b7c584), the [Linux first-use check](https://github.com/TryUniCAD/Kit/actions/runs/52614804994/job/162814897584) passed again.
The [advice polling fixture](https://github.com/TryUniCAD/Kit/actions/runs/52614804994/job/162814897338) then failed to acquire a database lock during cleanup.
The [integrated revision](https://github.com/TryUniCAD/Kit/commit/decbc6dba18dc9d3f49cd198a6e7e84ec8026795) incorporates [the accepted progress snapshot](https://github.com/TryUniCAD/Kit/commit/6368fb8249b00bf30d5e8324dbed0e0de24b6351), publishes each idle report atomically and bounds the cleanup wait.
All 12 focused checks passed on Python 3.11.15 and 3.14.6. The [5/5 review](https://github.com/TryUniCAD/Kit/pull/951#pullrequestreview-6551892959) covered 27 of 42 changed files.
[PR #951](https://github.com/TryUniCAD/Kit/pull/951) merged at [`94d88da833`](https://github.com/TryUniCAD/Kit/commit/94d88da8335b1183b82334c01ce1ef45e070ba42) after [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/job/162850304856).
The [installed example](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/job/162839389990) and [polling check](https://github.com/TryUniCAD/Kit/actions/runs/52622042615/job/162839390104) both passed on Linux.
The [first-use task](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360501762) is complete for this example. The separate guide evaluation follows below.

[PR #612](https://github.com/TryUniCAD/Kit/pull/612) merged at [`ef7614c84c`](https://github.com/TryUniCAD/Kit/commit/ef7614c84c901d04f6be8d4314deadd217ae04fc) after [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52631331369/job/162878702213).
The [offline decoding task](Documentation/Reference/Research/AutomationSteps.md#decoderoptimisations-bounded-upstream-port) is complete. Six of eight reserved [document-property controls](Documentation/Maintenance/ConversionBacklog.md#b04-sw2026-partprops-empty) still lack independent captures.

[PR #950](https://github.com/TryUniCAD/Kit/pull/950) merged at [`20099b7e38`](https://github.com/TryUniCAD/Kit/commit/20099b7e385d24e0b98c42842a4283357ba4634e) after [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52636056948/job/162895697944).
The [CLI retry task](Documentation/Maintenance/ConversionBacklog.md#b10-clirecovery) verified that a refused conversion preserves both files and that the retry succeeds at an unused path. B10 user evaluation remains open.

### Integration on 2026-12-30

[PR #949](https://github.com/TryUniCAD/Kit/pull/949) merged at [`15119cb50c`](https://github.com/TryUniCAD/Kit/commit/15119cb50c03ad31915fe803594a045e0974f023) after [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52641031980/job/162913065796).
The [installed inventory](https://github.com/TryUniCAD/Kit/actions/runs/52641031980/job/162903270498) and [support matrix](https://github.com/TryUniCAD/Kit/actions/runs/52641031980/job/162903270504) passed on the merged files. The [format task](Documentation/Maintenance/ConversionBacklog.md#b01-formatverification) is complete. B01 now records the version limits. B12 conversion acceptance remains open.

[PR #956](https://github.com/TryUniCAD/Kit/pull/956) merged at [`b146317d21`](https://github.com/TryUniCAD/Kit/commit/b146317d21ebbd10c0bca80cf0bc54dc9198f9b3) after [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52647067010/job/162935629560).
The [ACT comparison](Documentation/Maintenance/ConversionBacklog.md#fusion-act-record-extents) covers the recorded archives. The unexplained bytes still block strict reads of the edited controls.

[PR #515](https://github.com/TryUniCAD/Kit/pull/515) merged at [`1abb72017c`](https://github.com/TryUniCAD/Kit/commit/1abb72017cf192a5ce3bd1f97e6e63176e158bc9).
The [B08 replay](Documentation/Changes/Fusion/Records/FusionActMirror.md) resolved ten record owners and checked five historical layouts in 19 files.
In four edited saves, a shorter component name moved the typed end back two bytes. The physical length stayed fixed.
The saved values remain unexplained. Both occurrence path layouts reproduced the same bytes with different fields.

### First conversion and guide evaluation on 2026-12-30

[PR #970](https://github.com/TryUniCAD/Kit/pull/970) merged at [commit e862a22a00](https://github.com/TryUniCAD/Kit/commit/e862a22a00e3ad46b13ddb8ce0d442c33937195e) after [queue acceptance](Documentation/Changes/Guides/FirstConversionEvaluation.md#queue-acceptance).
The [installed CLI exercise](Documentation/Changes/Guides/FirstConversionEvaluation.md#installed-workflow) preserved the 22.6 mm height and both occupied files.
The [rendered guide review](Documentation/Changes/Guides/FirstConversionEvaluation.md#rendered-review) covered 18 pages at 320 and 1280 CSS pixels.
The two technical tasks are complete. B10 and B11 remain blocked because no representative readers or session records were available. Native CAD acceptance remains separate.

## Next actions

1. For **B10 and B11**, [observe first use](Documentation/Maintenance/FirstUseEvaluation.md) with conversion operators and Python integrators. Record installation, format selection, conversion, inspection and recovery without undocumented assistance.
2. **B08** must verify how Fusion writes the [remaining ACT bytes](re/Fusion/ActMirror/Evidence/Report.json). Keep the four edited saves rejected pending native removal and substitution checks. Verify older path and parameter migration on unused mirror controls before extending strict reads.
3. For **B02**, replay the sealed P04 receipt with the original operator records. Compare the pinned P01–P04 sources with independent measurements from both applications. Resolve sketch constraints, boss directions and cut selections. Track [A02d, A04c and A05c](Documentation/Reference/Research/AutomationSteps.md). Keep P05 unused until the rules are fixed.
4. For **B03–B05**, compare qualified graphs and prove the field rules. Generate each target from portable features. Verify edits, restoration, rebuild, save and fresh reopen in both directions.

**B06** and **B07** extend coverage to part histories, assemblies, configurations and drawings. **B09** adds the remaining adapter families.
**B12** verifies the direction and version matrix. **B13** runs the unattended pilot. **B14** qualifies the release.
The [support matrix](Documentation/Reference/Operations/SupportMatrix.md) records the current limits.

### B02 evidence order

1. Replay the [original P04 cut receipt](Documentation/Changes/Research/Controller/Admission/SealedCutReadback.md) with its private plan and measurements. Check all eleven variants against both saved archive sets.
2. Combine the independently sealed SOLIDWORKS and [Fusion](Documentation/Changes/Research/Controller/Admission/RecoveredFusionEvidence.md) observations. Resolve sketch constraints, operand order, feature history and cut support before declaring semantic equivalence.
3. Evaluate the frozen rules on P02. Keep P05 unseen until holdout evaluation. A06b still needs independently observed equal, different and ambiguous pairs.

## Maintenance

Update the backlog whenever a task is claimed, changes scope, becomes blocked, opens a PR or gains completion evidence.
Update this roadmap when a milestone or the production support boundary changes.
Keep implementation status in its owning register and link it here.
An open PR, successful decode, green PR check or application screenshot alone never completes a conversion milestone.
Follow [AGENTS.md](AGENTS.md) and the [documentation review procedure](Documentation/Maintenance/Review.md).
