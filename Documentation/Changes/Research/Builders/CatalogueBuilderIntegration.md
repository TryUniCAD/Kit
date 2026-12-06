# Integrate the bounded catalogue builder stack

## Behavior and scope

This delivery combines eight existing SOLIDWORKS research PRs on `main`.
The catalogue gains qualification-only chamfer, simple-hole, inward-shell, move, scale, neutral-draft and unmerged mirror builders.
It also preserves primary first-phase failures when cleanup fails.
The repaired fillet and chamfer validation from accepted prerequisite integration remains present.

The parent coordinator closed the eight original PRs after verified source inclusion.
Their branches and exact heads remain retained.
The original PRs are closed unmerged; this integration remains a separate open delivery.
Merging this integration delivers their content; it does not merge or close their original PR records.
No selected change is excluded.
Original PR disposition remains a separate authorized operation.
No production adapter, native format writer or supported conversion boundary changes.

## Provenance

| Original PR                                       | Included source head                       | Scope                                                    |
| ------------------------------------------------- | ------------------------------------------ | -------------------------------------------------------- |
| [#495](https://github.com/TryUniCAD/Kit/pull/495) | `136c501dfd2010efb4b5350cbc1332d9697e466f` | Repaired bounded angle-distance chamfer                  |
| [#498](https://github.com/TryUniCAD/Kit/pull/498) | `4ce3123081e39790a0d4ac098aeb236d9d4b3d4f` | Typed simple hole and strict profile/body scope          |
| [#506](https://github.com/TryUniCAD/Kit/pull/506) | `6b6e7846ab43bd292b1dd2c08743522ebd1f0f92` | Inward shell                                             |
| [#509](https://github.com/TryUniCAD/Kit/pull/509) | `4acbf49b88947667327976f9784ec179d3464f54` | Positive-X body move                                     |
| [#512](https://github.com/TryUniCAD/Kit/pull/512) | `aab594b3aaf135b79b228274825258ad155e77f9` | Uniform origin scale and rollback identity               |
| [#517](https://github.com/TryUniCAD/Kit/pull/517) | `cb9fbb1f0187613dedd60ed4a569aa5dec497854` | Inward neutral draft and corrected source-bound verifier |
| [#520](https://github.com/TryUniCAD/Kit/pull/520) | `c2243b7fa67a52666d9cb493ff65783070f9f66a` | First-phase primary failure preservation                 |
| [#521](https://github.com/TryUniCAD/Kit/pull/521) | `ed85a267df84e1f9fbe773b00a2c8e229a0fa135` | Bounded mirror and independent measured-body mass        |

The integration starts at main `3dda0a44c5cda9dd731fa678c80cfecea1d98c85`.
All eight source heads are retained as ancestors.
The final two branches are siblings of the neutral-draft delivery.
The [integration proof](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/IntegrationProof.json) records ancestry and unchanged historical evidence hashes.
The narrow cleanup helper copied by PR #520 remains the only dependency on PR #489.
No other unmerged PR #489 content is imported.

## Use and configuration

Use the existing research catalogue commands and qualification capture mode.
The [research CLI guide](../../../Tasks/ResearchCommandLine.md) describes the commands and prerequisites.
Existing recipe names, explicit case files and unsupported-mode refusals remain unchanged.
This integration introduces no command or configuration option.

## Planning source correction

The combined planning links exceed the existing per-source review budget when the long foundation verification history is duplicated.
The complete foundation task record is retained in [PreservedPlanningClaim.json](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/PreservedPlanningClaim.json).
`Links.json` keeps its ownership, dependencies, blockers and exit condition, with a direct history link.
The collector limit and completeness assertions remain unchanged.
The [existing source-budget gotcha](../../../Gotchas/Research/Planning/Provenance/PlanningClaimSourceBudget.md) explains this boundary.

## Verification and limitations

The integration retains the original source-bound native receipts without rewriting their verdicts.
No native application, decoder or CAD oracle runs for this integration.
Historical compiler, native and recovery measurements apply to their recorded producers and verifiers.
They do not establish native qualification of this new composition.

The [process report](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/ProcessReport.xml) records the current process and compile-only checks.
Fresh PR CI, configured current-head approval and merge-group acceptance remain separate delivery requirements.
Discovery admission, unsupported feature modes, unresolved decoding, portable conversion and full CAD acceptance remain unfinished.
This delivery does not change the roadmap milestone or production support boundary.

The [sparse planner import gotcha](../../../Gotchas/Git/SparseResearchPlannerImports.md) records the initial missing-import failures and tracked-script hydration.

The first process run passed 210 checks and failed 17 before planner assertions because sparse imports were absent.
After tracked-script hydration, all 17 affected checks passed in 114.86 seconds.
All 227 selected process cases therefore have passing evidence across the retained executions.
Four planning process checks also passed.
The first generated-budget check used the earlier committed oversized source snapshot and remained rejected.
Its final committed-snapshot rerun is recorded separately in the [verification receipt](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/Verification.json).
All 31 changed Python test files passed Black checking.
Integration-owned prose and planning links passed Prettier checking; 19 planning views regenerated and matched recorded sources.

The final committed-snapshot generated-budget process passed in 80.52 seconds with all completeness assertions unchanged.
All 17 planning source hashes match their committed Git blobs.

## Current-head C# analysis repair

The first integration analysis reported 91 blocking source findings.
The [unchanged classified findings](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/Ci/InitialCsharpClassification.json) and [repair receipt](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/Ci/CsharpRepair.json) retain the failed revision, artifact and original SARIF digest.
No query, classification rule or CI gate changes.

The repair keeps all 44 finite-value identity checks exact through typed `Double.Equals` calls.
It preserves 42 required COM conversions through explicitly object-typed generic cast and safe-reference boundaries.
Direct null refusals retain both draft-face guards and their original errors.
The frame-flip condition uses equivalent short-circuit Boolean operations.
The cleanup helper records and rethrows secondary failures; the first-phase owner always rethrows the original exception with its stack.

The earlier ten-file byte comparison belongs to initial integration head `1b65adcf868dd8aa266051e27965608a75db7bd2`.
Subsequent source amendments are explicit in the repair receipt; historical native receipts remain unchanged.
Four complete capture compiler processes passed in 9.16 seconds without starting CAD.
The initial compiler syntax failure remains retained.
Fresh remote analysis and review are still required.

The [build-mode interop gotcha](../../../Gotchas/Research/Workers/SolidWorks/Compilers/CodeqlNoBuildInteropTypes.md) explains the static type boundary.
The [finally rethrow gotcha](../../../Gotchas/Research/Workers/SolidWorks/Compilers/RethrowInsideFinally.md) records the real compiler refusal and stack-preserving repair.

The repaired composition passed all 227 selected process checks in 273.54 seconds.
The [repaired report](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/RepairedProcessReport.xml) and source hashes bind this execution; no CAD application started.

## Accepted lifecycle integration conflict repair

Main `679457827236f2ed79ebfb46614cc16e20149c8f` merged lifecycle PR #529 after builder head `de1354da96625964b64f925b3a9d98b4c100697a` passed its earlier gates.
This repair preserves both histories and all eight original builder heads.
The accepted bounded cleanup dispatcher remains byte-identical to main.
The first-phase owner retains its original-primary stack protection while both phase document-count guards recognize the accepted retained-document roster.
Automatic builder admission, stage process identity and failure-finalization composition retain both deliveries.
Both planning/register contributions are combined and generated views rebuilt.

Four complete capture compiler processes passed in 9.05 seconds.
Both real failure-diagnostic and concurrent telemetry process checks passed in 16.99 seconds.
These checks started no CAD application.
The [conflict integration proof](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/MainConflictIntegration.json) records exact parent revisions, source hashes and reports.
The 61 original evidence files remain unchanged.
Fresh exact-head CI, actual configured approval and native merge-group acceptance remain required.
No native or product CAD qualification is transferred to this composition.

## Disabled campaign coverage repair

The first merge-group candidate `84f95d95b3ef699e1a7ee7b41bc14e82c7674224` failed the disabled-mode subprocess fixture after its public prepare command succeeded.
Its count of 17 predated seven integrated qualification builders.
The fixture now checks all 26 independently authored aliases as exactly 24 groups, including the two shared legacy groups and both unsupported surface entries.
It also requires untouched pending/unsupported states, zero attempts, no native verification and no builder-job or model-budget file.
No production registry, command behavior, assertion gate or queue policy changes.
The [fixture coverage gotcha](../../../Gotchas/Research/Planning/DisabledCampaignFixtureCoverage.md) and [repair receipt](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/DisabledModeRepair.json) preserve the cause and exact process evidence.
Fresh current-head CI and configured approval, then complete queue acceptance, remain required.

All seven disabled-mode, registry and enabled prepare/resume subprocess cases passed from clean committed source `3641c27373f3ba50e3ddd8a513e2145a25813440` in 27.84 seconds.
The raw initial local failure reports remain losslessly archived; no unit tests or native application ran.

## Written campaign repeatability coverage

Candidate `4cb5b03f891c133974df945d94572e144031e03a` exposed the same obsolete cardinality in the separate written-campaign subprocess fixture on both Linux shard 10 and Windows shard 6.
The public prepare command succeeded; the count-only assertion still required 17 after the independent recipe roster expanded to 24.
The fixture now requires the exact independent registered and legacy/unsupported recipe identities while retaining written-spec equality, one entry per recipe, stable repeated entries, next-recipe fingerprints and no native verification.
The [campaign repair receipt](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/CampaignCoverageRepair.json) pins both failed jobs and fresh process evidence.
No production code, queue assertion or test selection changes.

All eight campaign repetition, unsupported recipe, disabled-mode and registry process cases passed in 34.65 seconds without native application execution.

## Disposable admission checkout teardown

Candidate `d34e07793437c1545c5095890722eb6611b8f38c` passed 419 Linux shard-15 cases but failed one teardown while Git commit-graph data appeared in its temporary clone.
The affected admission fixture and cleanup were unchanged from main; the failed runner did not record the writer identity.
The fixture now disables automatic maintenance only in its disposable clone before hydration and commit, preserving all admission assertions, strict cleanup confinement and error propagation.
Seven real admission process cases passed in 64.09 seconds; the escape case also passed in 8.54 seconds with forced host maintenance settings.
A real foreground positive control launched maintenance and commit-graph writing, while the repaired fixture trace contained neither child.
The [teardown gotcha](../../../Gotchas/Git/DisposableCloneMaintenanceOutlivesCommit.md) and [revision-bound receipt](../../../../re/automation/Acceptance/CatalogueBuilderIntegration/FusionTeardownRepair.json) record attribution and limitations.
No native application, unit test, gate relaxation or production behavior change is involved; fresh CI, actual approval and complete native queue acceptance remain required.
