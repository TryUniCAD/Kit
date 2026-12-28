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

This snapshot covers [main at 7034e58a55](https://github.com/TryUniCAD/Kit/tree/7034e58a5500b78d31d88c7cb1ba30f018397d9e) on 2026-12-28.
The [support matrix](Documentation/Reference/Operations/SupportMatrix.md) records file types, version gaps and directional evidence.
Open PR work is listed separately in the backlog.
The previous 22/100 estimate is retired because it counted historical capabilities that no longer describe the production adapter.
No replacement percentage is claimed without a complete acceptance matrix.

| Family                  | Production position at this revision                                                                                                      | Remaining product requirement                                                                       |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| SOLIDWORKS              | Part and assembly reader. The bounded part writer supports a Front-plane line-loop blind boss with matching offline measurement evidence. | Broader generative writing, semantic reads and qualified editable routes.                           |
| Fusion                  | Public reader and writer for qualified parameter, circle, rectangle, cylinder, cuboid and frustum graphs.                                 | General portable feature graphs, broader schemas, configurations and qualified cross-format routes. |
| FreeCAD                 | Archive reader and writer with geometry, feature and assembly paths.                                                                      | Per-version semantic coverage and measured acceptance for each claimed conversion direction.        |
| CATIA V5                | Part/product adapter with bounded native interpretation and preservation paths.                                                           | Complete geometry, parametric history and independently measured native conversion.                 |
| NX                      | No production adapter on this main revision. Historical PR #115 is closed without merge.                                                  | Qualified semantic reads and independent editable writing.                                          |
| Creo                    | No production adapter on this main revision. Historical PR #117 is closed without merge.                                                  | Qualified semantic reads and independent editable writing.                                          |
| Rhino                   | No production adapter on this main revision.                                                                                              | Format/version contract, reader, writer and target acceptance.                                      |
| AutoCAD                 | No standalone production adapter on this main revision. Fusion drawing codecs are a separate bounded path.                                | Format/version contract, neutral drawing model and qualified standalone routes.                     |
| Kit JSON and shared SDK | Neutral model, serialization, discovery, conversion API, CLI and packaging exist.                                                         | Complete route evidence, operational hardening, user evaluation and release qualification.          |

The bounded [Fusion offset-start reader](Documentation/Changes/Fusion/Readers/FusionOffsetStartReader.md) extends strict SDK and CLI inspection to untapered XY circular two-sided NewBody extrusions with signed start placement.
Its five owned parameter roles and saved solid must agree with the existing native identity and geometry proofs.
The document remains read-only; native writing and editable target acceptance retain their existing gates.

Registration, same-format reconstruction and retained native bytes do not establish cross-format editability.
See [format selection](Documentation/Tasks/SelectFormat.md) and the [Fusion public contract](Documentation/Changes/Fusion/Adapter/FusionPublicAdapter.md).
The [measured SOLIDWORKS part requirements](Documentation/Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md) define the writer's supported geometry and measurement gate.
[Measured Kit JSON interchange](Documentation/Changes/Commands/Parts/SolidworksMeasuredJson.md) uses that gate for eligible Kit-generated sources and native destinations. Broader vendor-authored part and assembly interchange remains open.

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
Choosing that matrix is backlog task B01, not permission to discard required source information.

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

## Next actions

1. [Tracking and form reports](https://github.com/TryUniCAD/Kit/pull/508) merged at `2d869bc6f9`. Integrate the [remaining Fusion readers](Documentation/Maintenance/ConversionBacklog.md#fusion-reader-delivery) in dependency order. Land top-face offset and blind hole together in #510, then body mirror in #515. #513 merged into #510 at `a3f1cbf674`. Verify current approval and merge-group acceptance for each delivery.
2. Keep the [four edited offset, hole and mirror saves](re/CadMirrorStrict20261205/Evidence/EditedAct/Report.json) rejected until the two trailing ACT bytes have a proven meaning. Check the rules on independent files before expanding the supported profiles. The [Move pilot](https://github.com/TryUniCAD/Kit/pull/508) used a single exposed edit. The [mirror census](Documentation/Changes/Ci/Testing/Refusals/MirrorSchemaDiagnostics.md) identifies five older class versions that still need field evidence.
3. For **B02**, replay the [sealed P04 cut readback](Documentation/Reference/Research/AutomationSteps.md#a02d-pairedcutadmission) with the original operator records. Compare the pinned P01–P04 source files with independent measurements from both applications. Resolve sketch constraints, boss directions and cut selections. Keep P05 unused until the rules are fixed. The [automation register](Documentation/Reference/Research/AutomationSteps.md) records the remaining A02d, A04c and A05c evidence.
4. For **B03–B05**, compare qualified graphs and prove the field rules. Generate each target from portable features. Verify edits, restoration, rebuild, save and fresh reopen in both directions.

The [work register](Documentation/Maintenance/ConversionBacklog.md#work-register) tracks all 14 roadmap items. Four scoped tasks are in progress alongside B02 as of 2026-12-28.

- **B01** · [#949](https://github.com/TryUniCAD/Kit/pull/949) checks public format identifiers, aliases and read/write directions against the [support matrix](Documentation/Reference/Operations/SupportMatrix.md). Vendor version commitments still require evidence.
- **B08** · `B08-FusionActExtent` compares record boundaries in additional Fusion edits and controls. Keep the unexplained bytes out of the accepted reader until independent evidence establishes their meaning.
- **B10** · [#950](https://github.com/TryUniCAD/Kit/pull/950) checks that users can retry a refused conversion without losing either file. The [measured part work](Documentation/Maintenance/ConversionBacklog.md#b10-measuredpartjson) has a separate owner.
- **B11** · [#951](https://github.com/TryUniCAD/Kit/pull/951) installs the wheel and runs the first-use example outside the checkout. The CLI and documentation still need representative users to evaluate installation, conversion and recovery.

**B06** and **B07** expand qualified routes to part histories, assemblies, configurations and drawings. **B09** adds the remaining adapter families. **B12** verifies the direction and version matrix, **B13** runs the unattended pilot and **B14** qualifies the release.

## Maintenance

Update the backlog whenever a task is claimed, changes scope, becomes blocked, opens a PR or gains completion evidence.
Update this roadmap when a milestone or the production support boundary changes.
Keep implementation status in its owning register and link it here.
An open PR, successful decode, green PR check or application screenshot alone never completes a conversion milestone.
Follow [AGENTS.md](AGENTS.md) and the [documentation review procedure](Documentation/Maintenance/Review.md).
