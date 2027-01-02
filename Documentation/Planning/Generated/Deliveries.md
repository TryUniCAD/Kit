# Open delivery collision inventory

Observed 2027-01-02; contacts are PR authors, not inferred owners. Refresh live head/base/checks before starting work.

| PR | Scope | Contact | Head → base |
| --- | --- | --- | --- |
| [#94](https://github.com/TryUniCAD/Kit/pull/94) | Superseded by #158: feat: add deterministic CAD research readers and worker orchestration | Stephen316 | docs/automation-plan → main |
| [#120](https://github.com/TryUniCAD/Kit/pull/120) | chore: publish decode evidence and remove retired branding | Stephen316 | codex/verified-solidworks-decodes → main |
| [#121](https://github.com/TryUniCAD/Kit/pull/121) | feat(solidworks): build generative archives and native construction research | fyoz | codex/solidworks-2026-native → main |
| [#158](https://github.com/TryUniCAD/Kit/pull/158) | feat(research): automate deterministic CAD decoding and evidence | jdharcourt | feat/pr94-automation-only-20261117 → main |
| [#169](https://github.com/TryUniCAD/Kit/pull/169) | Score how completely both readers decode the pinned corpus | Stephen316 | codex/read-scoreboard → main |
| [#200](https://github.com/TryUniCAD/Kit/pull/200) | Read bounded SOLIDWORKS configuration master bridge | fyoz | codex/solidworks-config-direct-owner → main |
| [#225](https://github.com/TryUniCAD/Kit/pull/225) | Model the bounded SOLIDWORKS configuration sheet metal master | fyoz | codex/solidworks-config-sheet-metal → main |
| [#232](https://github.com/TryUniCAD/Kit/pull/232) | feat(solidworks): read bounded part material visuals | fyoz | codex/solidworks-part-visual-member → main |
| [#236](https://github.com/TryUniCAD/Kit/pull/236) | Write receipt-gated native SOLIDWORKS assemblies | fyoz | codex/solidworks-nested-assembly-delivery → main |
| [#237](https://github.com/TryUniCAD/Kit/pull/237) | feat(solidworks): publish measured native full ellipse bosses | fyoz | codex/solidworks-ellipse-delivery → main |
| [#238](https://github.com/TryUniCAD/Kit/pull/238) | Write and round-trip measured SOLIDWORKS 2026 Standard sweeps | fyoz | codex/solidworks-sweep-main-delivery → main |
| [#239](https://github.com/TryUniCAD/Kit/pull/239) | Write measured SOLIDWORKS 2026 circular blind bosses | fyoz | codex/solidworks-circle-measured-main → main |
| [#240](https://github.com/TryUniCAD/Kit/pull/240) | Write and read measured SOLIDWORKS 2026 distance chamfers | fyoz | codex/solidworks-measured-distance-chamfer → main |
| [#242](https://github.com/TryUniCAD/Kit/pull/242) | Write the measured SOLIDWORKS planar mate assembly | fyoz | codex/solidworks-measured-planar-mates → codex/solidworks-nested-assembly-delivery (stack parent #236) |
| [#243](https://github.com/TryUniCAD/Kit/pull/243) | Write editable SOLIDWORKS 2026 local linear patterns | fyoz | codex/solidworks-measured-linear-pattern → main |
| [#244](https://github.com/TryUniCAD/Kit/pull/244) | feat(solidworks): publish measured principal revolutions | fyoz | codex/solidworks-measured-principal-revolve → main |
| [#245](https://github.com/TryUniCAD/Kit/pull/245) | feat(solidworks): recover measured native-saved sweep history | fyoz | codex/solidworks-saved-sweep-read → codex/solidworks-sweep-main-delivery (stack parent #238) |
| [#246](https://github.com/TryUniCAD/Kit/pull/246) | feat(solidworks): publish the measured intact freecad box | fyoz | codex/solidworks-measured-fcstd-box → main |
| [#247](https://github.com/TryUniCAD/Kit/pull/247) | feat(solidworks): publish six measured thin revolutions | fyoz | codex/solidworks-measured-thin-revolve → codex/solidworks-measured-principal-revolve (stack parent #244) |
| [#248](https://github.com/TryUniCAD/Kit/pull/248) | feat(solidworks): publish measured revolve end modes | fyoz | codex/solidworks-measured-revolve-ends → codex/solidworks-measured-principal-revolve (stack parent #244) |
| [#249](https://github.com/TryUniCAD/Kit/pull/249) | feat(solidworks): publish the measured selected stock cut | fyoz | codex/solidworks-measured-two-stock-circle → codex/solidworks-circle-measured-main (stack parent #239) |
| [#250](https://github.com/TryUniCAD/Kit/pull/250) | Measure and seal native SOLIDWORKS open-shell sources | fyoz | codex/solidworks-shell-source-evidence → main |
| [#252](https://github.com/TryUniCAD/Kit/pull/252) | Construct SOLIDWORKS open-shell candidates from neutral models | fyoz | codex/solidworks-open-shell-construction → codex/solidworks-measured-distance-chamfer (stack parent #240) |
| [#254](https://github.com/TryUniCAD/Kit/pull/254) | Publish the measured SOLIDWORKS rectangular geometry fallback | fyoz | codex/solidworks-measured-local-import → main |
| [#255](https://github.com/TryUniCAD/Kit/pull/255) | Read saved SOLIDWORKS 2026 inward open shells through the strict adapter | fyoz | codex/solidworks-open-shell-typed-read → codex/solidworks-measured-distance-chamfer (stack parent #240) |
| [#256](https://github.com/TryUniCAD/Kit/pull/256) | Read attached SOLIDWORKS radius children through the strict adapter | fyoz | codex/solidworks-attached-radius-child → codex/solidworks-circle-measured-main (stack parent #239) |
| [#257](https://github.com/TryUniCAD/Kit/pull/257) | Prove exact retained rollback for saved SOLIDWORKS open shells | fyoz | codex/solidworks-open-shell-rollback → codex/solidworks-open-shell-typed-read (stack parent #255) |
| [#258](https://github.com/TryUniCAD/Kit/pull/258) | Write the measured native SOLIDWORKS width-to-depth equation | fyoz | codex/solidworks-measured-width-depth → main |
| [#259](https://github.com/TryUniCAD/Kit/pull/259) | Publish the measured SOLIDWORKS concave local solid | fyoz | codex/solidworks-measured-concave-import → codex/solidworks-measured-local-import (stack parent #254) |
| [#260](https://github.com/TryUniCAD/Kit/pull/260) | Read assigned SOLIDWORKS part materials | odinglyn0 | codex/solidworks-sdk-assigned-material → main |
| [#261](https://github.com/TryUniCAD/Kit/pull/261) | Read cold rotated SOLIDWORKS mate groups | fyoz | codex/solidworks-measured-rotated-mates → codex/solidworks-measured-planar-mates (stack parent #242) |
| [#262](https://github.com/TryUniCAD/Kit/pull/262) | Read cold SOLIDWORKS inward open shells | odinglyn0 | codex/solidworks-cold-open-shell-read → codex/solidworks-open-shell-typed-read (stack parent #255) |
| [#296](https://github.com/TryUniCAD/Kit/pull/296) | docs: plan deterministic SOLIDWORKS reader and writer delivery | Stephen316 | docs/solidworks-reader-writer-plan → main |
| [#299](https://github.com/TryUniCAD/Kit/pull/299) | feat(fusion): read saved fixed-corner cuboids | Stephen316 | codex/fusion-saved-cuboid-roundtrip → main |
| [#301](https://github.com/TryUniCAD/Kit/pull/301) | fix(fusion): preserve narrow snapshots with native rim fillet packs | jdharcourt | feat/native-conversion-campaign-20261125 → main |
| [#303](https://github.com/TryUniCAD/Kit/pull/303) | feat(research): record Fusion saved-cuboid writer evidence | Stephen316 | codex/fusion-saved-cuboid-writer → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#307](https://github.com/TryUniCAD/Kit/pull/307) | feat(research): generate source-free Fusion cuboid candidates | Stephen316 | codex/fusion-saved-cuboid-generation → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#313](https://github.com/TryUniCAD/Kit/pull/313) | fix(fusion): validate saved cuboid snapshot ownership | Stephen316 | codex/fusion-saved-cuboid-snapshot-ownership → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#314](https://github.com/TryUniCAD/Kit/pull/314) | feat(research): prepare ordered P03 constrained Boss intent | Stephen316 | codex/p03-constrained-boss-intent → main |
| [#318](https://github.com/TryUniCAD/Kit/pull/318) | feat(research): generate independent Fusion cuboid snapshots | Stephen316 | codex/fusion-generated-snapshot → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#325](https://github.com/TryUniCAD/Kit/pull/325) | feat(research): generate source-bound P03 constrained Boss candidates | Stephen316 | codex/p03-constrained-boss-candidate → main |
| [#326](https://github.com/TryUniCAD/Kit/pull/326) | feat(research): preserve saved Fusion cuboid parameter bindings | Stephen316 | codex/fusion-saved-parameter-bindings → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#327](https://github.com/TryUniCAD/Kit/pull/327) | feat(research): preserve saved Fusion named cameras | Stephen316 | codex/fusion-saved-named-cameras → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#328](https://github.com/TryUniCAD/Kit/pull/328) | docs(research): record independent P03 Boss SDK readback | Stephen316 | codex/p03-independent-sdk-readback → codex/p03-constrained-boss-candidate (stack parent #325) |
| [#329](https://github.com/TryUniCAD/Kit/pull/329) | feat(research): observe source-bound Boss direction ownership | Stephen316 | codex/p03-direction-owner-evidence → codex/p03-constrained-boss-candidate (stack parent #325) |
| [#330](https://github.com/TryUniCAD/Kit/pull/330) | fix(research): preserve P03 keyword dimension order | Stephen316 | codex/sw-p03-dimension-keyword-order → codex/p03-constrained-boss-candidate (stack parent #325) |
| [#331](https://github.com/TryUniCAD/Kit/pull/331) | feat(research): regenerate empty Fusion configuration envelope | Stephen316 | codex/fusion-saved-config-envelope → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#333](https://github.com/TryUniCAD/Kit/pull/333) | feat(research): generate authored Fusion material properties | Stephen316 | codex/fusion-saved-material-properties → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#335](https://github.com/TryUniCAD/Kit/pull/335) | docs(research): record pinned P03 public admission evidence | Stephen316 | codex/p03-public-admission-matrix → codex/p03-constrained-boss-candidate (stack parent #325) |
| [#336](https://github.com/TryUniCAD/Kit/pull/336) | fix(fusion): retain material resource folders in public JSON | Stephen316 | codex/fusion-material-folder-json → main |
| [#337](https://github.com/TryUniCAD/Kit/pull/337) | feat(research): generate distinct Fusion material appearances | Stephen316 | codex/fusion-distinct-material-appearances → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#338](https://github.com/TryUniCAD/Kit/pull/338) | docs(research): record constrained P03 native lifecycle | Stephen316 | codex/sw-p03-native-lifecycle-evidence → codex/p03-constrained-boss-candidate (stack parent #325) |
| [#339](https://github.com/TryUniCAD/Kit/pull/339) | feat(research): replay the witnessed P03 Fusion Boss | Stephen316 | codex/p03-fusion-boss-request → codex/p03-constrained-boss-candidate (stack parent #325) |
| [#340](https://github.com/TryUniCAD/Kit/pull/340) | fix(solidworks): consolidate bounded partition decoding and owner research | Stephen316 | codex/sw-active-partition-vertex-read → main |
| [#341](https://github.com/TryUniCAD/Kit/pull/341) | feat(research): generate scoped Fusion Design texture placement | Stephen316 | codex/fusion-design-texture-placement → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#342](https://github.com/TryUniCAD/Kit/pull/342) | feat(research): seal the P03 Fusion Boss witness plan | Stephen316 | codex/p03-fusion-native-plan → codex/p03-constrained-boss-candidate (stack parent #325) |
| [#343](https://github.com/TryUniCAD/Kit/pull/343) | docs(research): trace saved SOLIDWORKS trimmed curve records | Stephen316 | codex/sw-p03-trimmed-carrier-boundary → codex/sw-active-partition-vertex-read (stack parent #340) |
| [#344](https://github.com/TryUniCAD/Kit/pull/344) | feat(research): author Fusion legacy property streams | Stephen316 | codex/fusion-legacy-appearance-descriptor → codex/fusion-saved-cuboid-roundtrip (stack parent #299) |
| [#345](https://github.com/TryUniCAD/Kit/pull/345) | docs(research): trace the complete saved SOLIDWORKS active owner graph | Stephen316 | codex/sw-p03-active-owner-boundary → codex/sw-p03-trimmed-carrier-boundary (stack parent #343) |
| [#348](https://github.com/TryUniCAD/Kit/pull/348) | fix(solidworks): recover attributed active partition geometry | Stephen316 | codex/sw-p03-attributed-active-brep → codex/sw-active-partition-vertex-read (stack parent #340) |
| [#364](https://github.com/TryUniCAD/Kit/pull/364) | test(supervisor): make CheckWindow wait for a memory sample and outlast slow passes | usehoplite[bot] | codex/supervisor-window-sampling → main |
| [#365](https://github.com/TryUniCAD/Kit/pull/365) | chore(deps-dev): bump ruff from 0.17.5 to 0.17.6 | dependabot[bot] | dependabot/uv/ruff-0.17.6 → main |
| [#366](https://github.com/TryUniCAD/Kit/pull/366) | feat(solidworks): prepare offline blind-boss milestone candidates and tests | usehoplite[bot] | hoplite/olynthos-8e5509c7 → main |
| [#367](https://github.com/TryUniCAD/Kit/pull/367) | docs(research): reconcile the automation register with merged PR 288 | usehoplite[bot] | codex/automation-register-pr288-status → main |
| [#368](https://github.com/TryUniCAD/Kit/pull/368) | docs(solidworks): add feature-family and version coverage table | usehoplite[bot] | codex/solidworks-family-version-coverage → main |
| [#369](https://github.com/TryUniCAD/Kit/pull/369) | docs(research): record SOLIDWORKS sketch dimension field search | usehoplite[bot] | codex/sketch-dimension-fields → main |
| [#370](https://github.com/TryUniCAD/Kit/pull/370) | docs(research): audit the November 25 capture-failure records | usehoplite[bot] | codex/nov25-capture-failures → main |
| [#371](https://github.com/TryUniCAD/Kit/pull/371) | docs(solidworks): admit the 2026 captured controls | usehoplite[bot] | codex/v2026-control-admission → main |
| [#372](https://github.com/TryUniCAD/Kit/pull/372) | docs(research): group committed SOLIDWORKS unresolved decodes | usehoplite[bot] | codex/nov25-unresolved-decodes → main |
| [#373](https://github.com/TryUniCAD/Kit/pull/373) | docs(research): SOLIDWORKS sketch circle and relation field candidates | usehoplite[bot] | codex/sketch-circle-relation-fields → main |
| [#374](https://github.com/TryUniCAD/Kit/pull/374) | docs(research): inventory SOLIDWORKS sketch streams | usehoplite[bot] | codex/sketch-stream-inventory → main |
| [#375](https://github.com/TryUniCAD/Kit/pull/375) | docs(planning): consolidate format and route support evidence | jdharcourt | feat/project-next-steps-20261127 → main |
| [#376](https://github.com/TryUniCAD/Kit/pull/376) | feat(cli): add focused format discovery and alias guidance | jdharcourt | feat/b10-cli-usability-20261127 → main |
| [#377](https://github.com/TryUniCAD/Kit/pull/377) | docs(guides): clarify first-use discovery and recovery | jdharcourt | feat/b11-documentation-usability-20261127 → main |
| [#378](https://github.com/TryUniCAD/Kit/pull/378) | docs(solidworks): identify unresolved feature definition evidence | usehoplite[bot] | offline/feature-definitions → main |
| [#379](https://github.com/TryUniCAD/Kit/pull/379) | test: verify solidworks analytic carriers offline | usehoplite[bot] | hoplite/solidworks-brep-carriers → main |
| [#380](https://github.com/TryUniCAD/Kit/pull/380) | Verify SOLIDWORKS sketch dimension record bindings | usehoplite[bot] | offline-sketch-dimension-records → main |
| [#381](https://github.com/TryUniCAD/Kit/pull/381) | fix(research): recover owned SOLIDWORKS capture sessions | usehoplite[bot] | codex/capture-resilience → main |
| [#382](https://github.com/TryUniCAD/Kit/pull/382) | feat(research): report offline timings and verify advisor opt-in | usehoplite[bot] | codex/offline-research-metrics → main |
| [#383](https://github.com/TryUniCAD/Kit/pull/383) | docs: audit solidworks later-phase coverage | usehoplite[bot] | hoplite/tegea-f1d4ae13--later-phases → main |
| [#384](https://github.com/TryUniCAD/Kit/pull/384) | refactor(solidworks): share proven archive field rules | usehoplite[bot] | codex/sw-header-bounds → main |
| [#385](https://github.com/TryUniCAD/Kit/pull/385) | fix(ci): fail queue CI Agg as soon as a candidate job fails | usehoplite[bot] | hoplite/sybaris-29ba7c65 → main |
| [#386](https://github.com/TryUniCAD/Kit/pull/386) | fix(ci): activate enterprise runtime planning independently of batching | usehoplite[bot] | codex/enterprise-runtime-activation → main |
| [#387](https://github.com/TryUniCAD/Kit/pull/387) | fix(ci): poll queue candidates conditionally from startup | usehoplite[bot] | codex/queue-early-poll → main |
| [#388](https://github.com/TryUniCAD/Kit/pull/388) | perf(ci): run redundant queue gates in parallel | usehoplite[bot] | codex/queue-gate-tail → main |
| [#389](https://github.com/TryUniCAD/Kit/pull/389) | perf(ci): select trusted phases inside light check jobs | usehoplite[bot] | codex/pr-inline-phase → main |
| [#390](https://github.com/TryUniCAD/Kit/pull/390) | perf(ci): cancel superseded breaking label runs | usehoplite[bot] | codex/pr-label-supersession → main |
| [#391](https://github.com/TryUniCAD/Kit/pull/391) | fix(tests): cache Windows fixture assembly across processes | usehoplite[bot] | codex/windows-fixture-cache → main |
| [#392](https://github.com/TryUniCAD/Kit/pull/392) | feat(planning): add scheduled scope board and organization project | jdharcourt | feat/project-todo-review-20261127 → main |
| [#393](https://github.com/TryUniCAD/Kit/pull/393) | feat(research): record unequal construction-axis Fusion revolutions | jdharcourt | feat/fusion-unequal-revolve-20261127 → main |
| [#394](https://github.com/TryUniCAD/Kit/pull/394) | feat(research): record independent two-sided Fusion drafts | jdharcourt | feat/fusion-two-sided-draft-20261127 → main |
| [#395](https://github.com/TryUniCAD/Kit/pull/395) | feat(research): decode signed offset starts on unequal two-sided extrusions | jdharcourt | feat/fusion-offset-start-20261127 → main |
| [#396](https://github.com/TryUniCAD/Kit/pull/396) | feat(fusion): read owned offset-start circular extrusions through sdk and cli | jdharcourt | feat/fusion-offset-sdk-reader-20261127 → main |
| [#397](https://github.com/TryUniCAD/Kit/pull/397) | feat(cad): qualify Fusion draft and rim reads with measured CLI parity | jdharcourt | feat/decoded-cad-read-write-20261127 → main |
| [#398](https://github.com/TryUniCAD/Kit/pull/398) | docs(planning): publish completed project import receipts | jdharcourt | feat/planning-import-receipts-20261128 → main |
| [#399](https://github.com/TryUniCAD/Kit/pull/399) | feat(review): replace comment reviews with an account authenticated github app | jdharcourt | feat/codex-reviewer-20261128-setup → main |
| [#400](https://github.com/TryUniCAD/Kit/pull/400) | feat(review): pin review runtime and react to mention requests | jdharcourt | feat/reviewer-model-reactions-20261128 → main |
| [#401](https://github.com/TryUniCAD/Kit/pull/401) | test(review): temporary live JSON contract review fixture | jdharcourt | feat/reviewer-live-smoke-20261128 → main |
| [#402](https://github.com/TryUniCAD/Kit/pull/402) | fix(review): review each revision independently of approval readiness | jdharcourt | fix/reviewer-review-on-change-20261128 → main |
| [#403](https://github.com/TryUniCAD/Kit/pull/403) | fix(research): report provisional holdout selections | Stephen316 | codex/provisional-inference-survivor → main |
| [#404](https://github.com/TryUniCAD/Kit/pull/404) | fix(solidworks): honor assembly tessellation opt-out | Stephen316 | codex/solidworks-assembly-tessellation → main |
| [#405](https://github.com/TryUniCAD/Kit/pull/405) | fix(research): restore solidworks native verification dispatch | Stephen316 | codex/solidworks-native-com-accessors → main |
| [#406](https://github.com/TryUniCAD/Kit/pull/406) | fix(fusion): bind writer acceptance to exact native measurements | Stephen316 | codex/fusion-writer-native-measurement → main |
| [#407](https://github.com/TryUniCAD/Kit/pull/407) | fix(review): restore hosted TLS and responsive mention reactions | jdharcourt | fix/reviewer-hosted-runtime-20261128 → main |
| [#408](https://github.com/TryUniCAD/Kit/pull/408) | fix(review): verify planning coverage and clarify review reports | jdharcourt | fix/reviewer-live-acceptance-20261128 → main |
| [#409](https://github.com/TryUniCAD/Kit/pull/409) | fix(review): retain complete sources before redundant patches | Stephen316 | codex/review-complete-source-budget → main |
| [#410](https://github.com/TryUniCAD/Kit/pull/410) | feat(review): add free webhook dispatch and fast mention-only reviews | jdharcourt | feat/reviewer-inline-findings-20261128 → main |
| [#411](https://github.com/TryUniCAD/Kit/pull/411) | fix(review): clear runtime security findings blocking the merge queue | usehoplite[bot] | fix/review-runtime-scan-findings → main |
| [#412](https://github.com/TryUniCAD/Kit/pull/412) | fix(review): clear latent review-script CodeQL findings and aggregation fixture failure | usehoplite[bot] | fix/review-latent-codeql-aggregate → main |
| [#413](https://github.com/TryUniCAD/Kit/pull/413) | fix(review): repair queue acceptance and approval gates | jdharcourt | feat/reviewer-live-deployment-20261129 → main |
| [#416](https://github.com/TryUniCAD/Kit/pull/416) | fix: give reviewers complete immutable source access and verified caching | jdharcourt | fix/reviewer-complete-context-root-20261129 → main |
| [#417](https://github.com/TryUniCAD/Kit/pull/417) | fix(review): resume incomplete source reviews | jdharcourt | fix/reviewer-continuation-20261130-2 → main |
| [#418](https://github.com/TryUniCAD/Kit/pull/418) | chore(deps): bump actions/create-github-app-token from 2.2.2 to 3.4.0 | dependabot[bot] | dependabot/github_actions/actions/create-github-app-token-3.4.0 → main |
| [#419](https://github.com/TryUniCAD/Kit/pull/419) | chore(deps-dev): bump zizmor from 1.32.0 to 1.33.1 | dependabot[bot] | dependabot/uv/zizmor-1.33.1 → main |
| [#420](https://github.com/TryUniCAD/Kit/pull/420) | chore(deps-dev): bump types-pywin32 from 312.0.0.20261104 to 312.0.0.20261122 | dependabot[bot] | dependabot/uv/types-pywin32-312.0.0.20261122 → main |
| [#432](https://github.com/TryUniCAD/Kit/pull/432) | fix(review): pre-size cheap scoped assessments and finalize outcomes | jdharcourt | fix/review-budget-completion-20261130 → main |
| [#434](https://github.com/TryUniCAD/Kit/pull/434) | chore(deps-dev): bump checkov from 3.4.6 to 3.4.8 | dependabot[bot] | dependabot/uv/checkov-3.4.8 → main |
| [#435](https://github.com/TryUniCAD/Kit/pull/435) | fix(ci): keep the CycloneDX update compatible with queue scans | dependabot[bot] | dependabot/uv/cyclonedx-bom-9.0.0 → main |
| [#437](https://github.com/TryUniCAD/Kit/pull/437) | feat(research): consolidate reader and writer verification | Stephen316 | codex/swarm-shared-semantic-20261201 → main |
| [#438](https://github.com/TryUniCAD/Kit/pull/438) | docs: record reader writer swarm delivery | Stephen316 | codex/swarm-reader-writer-registers → main |
| [#439](https://github.com/TryUniCAD/Kit/pull/439) | fix: preserve directory conflicts during bundle overwrite | Stephen316 | codex/swarm-shared-sdk-cli-20261201 → main |
| [#440](https://github.com/TryUniCAD/Kit/pull/440) | feat(solidworks): preserve boss ownership and measured readback | Stephen316 | codex/swarm-sw-semantic-closure → main |
| [#441](https://github.com/TryUniCAD/Kit/pull/441) | feat(fusion): extend strict reads and publish qualified separate-finish spans | Stephen316 | codex/fusion-closure-20261201 → main |
| [#449](https://github.com/TryUniCAD/Kit/pull/449) | feat(cli): automate format runs, folder comparison and native verification hosts | Stephen316 | codex/automatic-kit-run → main |
| [#451](https://github.com/TryUniCAD/Kit/pull/451) | fix(deps-dev): bump checkov from 3.4.8 to 3.4.11 | dependabot[bot] | dependabot/uv/checkov-3.4.11 → main |
| [#457](https://github.com/TryUniCAD/Kit/pull/457) | feat(cli): automate format runs, folder comparison and native verification hosts | Stephen316 | codex/automatic-kit-run-upstream → main |
| [#459](https://github.com/TryUniCAD/Kit/pull/459) | fix(solidworks): preserve native feature and sketch semantics | Stephen316 | codex/solidworks-native-semantics → main |
| [#460](https://github.com/TryUniCAD/Kit/pull/460) | chore(research): publish offline decodes and semantic backlog | jdharcourt | feat/cad-decoding-campaign-20261203 → main |
| [#461](https://github.com/TryUniCAD/Kit/pull/461) | feat(research): keep one reader alive for the decode session | Stephen316 | codex/solidworks-resident-reader → main |
| [#462](https://github.com/TryUniCAD/Kit/pull/462) | feat(research): share resident reader across solidworks catalogue workers | Stephen316 | codex/solidworks-catalogue-resident → main |
| [#463](https://github.com/TryUniCAD/Kit/pull/463) | test(research): retain ten serial solidworks native outcomes | Stephen316 | codex/solidworks-ten-report-20261203 → main |
| [#464](https://github.com/TryUniCAD/Kit/pull/464) | fix(solidworks): preserve typed readback after native saved edits | Stephen316 | codex/solidworks-saved-edit-fix-20261203 → main |
| [#465](https://github.com/TryUniCAD/Kit/pull/465) | chore(research): verify merged decoder against 79-part baseline | jdharcourt | feat/offline-merged-decoder-replay-20261204 → main |
| [#466](https://github.com/TryUniCAD/Kit/pull/466) | feat(research): batch SOLIDWORKS builds and fresh saved-edit checks on one desktop | Stephen316 | codex/solidworks-reader-writer-batching → main |
| [#467](https://github.com/TryUniCAD/Kit/pull/467) | feat(ci): run CodeQL once on non-decoding PRs and retain queue gates | jdharcourt | feat/decoding-research-ci-20261204 → main |
| [#468](https://github.com/TryUniCAD/Kit/pull/468) | feat: run continuous SOLIDWORKS catalogue chunks through kit run | Stephen316 | codex/solidworks-run-batch → main |
| [#469](https://github.com/TryUniCAD/Kit/pull/469) | fix(solidworks): preserve midplane extrusion intent | Stephen316 | codex/solidworks-catalogue-gap-repair → main |
| [#470](https://github.com/TryUniCAD/Kit/pull/470) | feat: measure generated keyword native inventory | Stephen316 | codex/native-inventory-mismatch → main |
| [#471](https://github.com/TryUniCAD/Kit/pull/471) | fix(research): bind catalogue native source evidence | Stephen316 | codex/native-capture-evidence-binding → main |
| [#472](https://github.com/TryUniCAD/Kit/pull/472) | fix(solidworks): consume selected primary extrusion dimension | Stephen316 | codex/native-depth-mismatch → main |
| [#473](https://github.com/TryUniCAD/Kit/pull/473) | fix(research): enable native defaults for modern solidworks programmes | Stephen316 | codex/explicit-root-run-defaults → main |
| [#474](https://github.com/TryUniCAD/Kit/pull/474) | feat(research): schedule retained catalogue native groups | Stephen316 | codex/catalogue-native-batching → main |
| [#475](https://github.com/TryUniCAD/Kit/pull/475) | fix: retry failed catalogue groups without replaying successful captures | Stephen316 | codex/catalogue-group-recovery → main |
| [#476](https://github.com/TryUniCAD/Kit/pull/476) | Decode measured SolidWorks and Fusion feature semantics with native evidence | jdharcourt | feat/cad-semantic-decoding-20261204 → main |
| [#477](https://github.com/TryUniCAD/Kit/pull/477) | Repair owned CAD capture and controller recovery with PC compile evidence | jdharcourt | feat/cad-capture-controller-20261204 → main |
| [#478](https://github.com/TryUniCAD/Kit/pull/478) | fix: preserve solidworks phase failure diagnostics | Stephen316 | codex/catalogue-failure-diagnostics → main |
| [#508](https://github.com/TryUniCAD/Kit/pull/508) | Decode Fusion tracking ownership and restore native form reports | jdharcourt | feat/cad-scope-completion-20261205 → main |
| [#510](https://github.com/TryUniCAD/Kit/pull/510) | Decode checked Fusion top-face offset and blind-hole semantics | jdharcourt | feat/fusion-offset-face-strict-20261205 → main |
| [#513](https://github.com/TryUniCAD/Kit/pull/513) | Decode checked blind-hole semantics and retained sketch snapshots | jdharcourt | feat/fusion-hole-strict-20261205 → feat/fusion-offset-face-strict-20261205 (stack parent #510) |
| [#515](https://github.com/TryUniCAD/Kit/pull/515) | Decode checked Fusion body mirror semantics | jdharcourt | feat/fusion-mirror-strict-20261205 → main |
| [#516](https://github.com/TryUniCAD/Kit/pull/516) | fix(review): require complete source assessment within existing limits | jdharcourt | fix/reviewer-source-completeness-20261205 → main |
| [#589](https://github.com/TryUniCAD/Kit/pull/589) | fix(deps): bump astral-sh/setup-uv from 10.4.0 to 10.4.2 | app/dependabot | dependabot/github_actions/astral-sh/setup-uv-10.4.2 → main |
| [#590](https://github.com/TryUniCAD/Kit/pull/590) | fix(deps): bump github/codeql-action/upload-sarif from faaa5d804fc648d0fdb28822a8e36cf7d0a6132c to ff2f1c621b7f889edc0d3c761ac2e6a3f8cdb0dd | app/dependabot | dependabot/github_actions/github/codeql-action/upload-sarif-ff2f1c621b7f889edc0d3c761ac2e6a3f8cdb0dd → main |
| [#591](https://github.com/TryUniCAD/Kit/pull/591) | fix(deps-dev): bump checkov from 3.4.11 to 3.4.14 | app/dependabot | dependabot/uv/checkov-3.4.14 → main |
| [#592](https://github.com/TryUniCAD/Kit/pull/592) | fix(deps-dev): bump cyclonedx-bom from 9.0.0 to 9.0.2 | app/dependabot | dependabot/uv/cyclonedx-bom-9.0.2 → main |
| [#593](https://github.com/TryUniCAD/Kit/pull/593) | fix(deps-dev): bump black from 26.10.1 to 26.12.0 | app/dependabot | dependabot/uv/black-26.12.0 → main |
| [#594](https://github.com/TryUniCAD/Kit/pull/594) | fix(deps-dev): bump types-pywin32 from 312.0.0.20261122 to 312.0.0.20261202 | app/dependabot | dependabot/uv/types-pywin32-312.0.0.20261202 → main |
| [#595](https://github.com/TryUniCAD/Kit/pull/595) | fix(deps-dev): bump semgrep from 1.187.0 to 1.188.0 | app/dependabot | dependabot/uv/semgrep-1.188.0 → main |
| [#600](https://github.com/TryUniCAD/Kit/pull/600) | consolidate research automation and evidence deliveries | Stephen316 | t3/research-stack-union → codex/research-stack-part-7 (stack parent #772) |
| [#611](https://github.com/TryUniCAD/Kit/pull/611) | feat: consolidate repository operations and decoder delivery | Stephen316 | t3/repository-operations-union → main |
| [#612](https://github.com/TryUniCAD/Kit/pull/612) | feat: consolidate reader and research deliveries | Stephen316 | codex/consolidate-reader-research → main |
| [#749](https://github.com/TryUniCAD/Kit/pull/749) | Discover independent SOLIDWORKS radius evidence from capture claims | Stephen316 | codex/sw-owner-evidence → codex/owner-evidence-part-4 (stack parent #776) |
| [#750](https://github.com/TryUniCAD/Kit/pull/750) | feat(research): select retained extrusion counterexamples | Stephen316 | codex/sw-extrusion-counterexamples → codex/sw-owner-evidence (stack parent #749) |
| [#751](https://github.com/TryUniCAD/Kit/pull/751) | fix(reader): bind exact sketch radii and arc lengths behind rounded labels | Stephen316 | codex/sketch-radius-scalars → main |
| [#752](https://github.com/TryUniCAD/Kit/pull/752) | Check SolidWorks capture API usage before native capture | Stephen316 | fix/api-preflight → codex/sw-owner-evidence (stack parent #749) |
| [#753](https://github.com/TryUniCAD/Kit/pull/753) | fix(reader): preserve open sketches and split trim planes | Stephen316 | fix/reader-scalar-binding → codex/sketch-radius-scalars (stack parent #751) |
| [#754](https://github.com/TryUniCAD/Kit/pull/754) | feat(capture): inventory solidworks features and configure shared inserts | Stephen316 | feat/registry-feature-coverage → codex/sw-owner-evidence (stack parent #749) |
| [#755](https://github.com/TryUniCAD/Kit/pull/755) | fix(capture): verify reference process identity through its held handle | Stephen316 | codex/reference-process-identity → main |
| [#756](https://github.com/TryUniCAD/Kit/pull/756) | feat(solidworks): read saved sketch slots, circular patterns and arc lengths | Stephen316 | codex/sldprt-sketch-pattern-records → main |
| [#757](https://github.com/TryUniCAD/Kit/pull/757) | feat(research): run the offline gap supervisor unattended on Windows | Stephen316 | codex/fork-gap-integration → codex/sw-owner-evidence (stack parent #749) |
| [#758](https://github.com/TryUniCAD/Kit/pull/758) | ci: scope PR CodeQL blocking to changed files for large PRs | app/usehoplite | hoplite/codeql-large-pr-workflow-pr-964bebe3 → main |
| [#759](https://github.com/TryUniCAD/Kit/pull/759) | feat(ci): fast-track decoding data and shard pr and queue checks | jdharcourt | feat/decoding-data-ci-218701b-1223 → main |
| [#760](https://github.com/TryUniCAD/Kit/pull/760) | fix(review): explain approval decisions and stop scoring failed reviews | jdharcourt | fix/review-reasons-20261223-2231 → main |
| [#479](https://github.com/TryUniCAD/Kit/pull/479) | feat(research): coordinate ready catalogue phase admission | Stephen316 | codex/catalogue-phase-coordination → main |
| [#480](https://github.com/TryUniCAD/Kit/pull/480) | feat(research): bound experimental learned catalogue commit margin | Stephen316 | codex/catalogue-commit-margin → main |
| [#481](https://github.com/TryUniCAD/Kit/pull/481) | Group fresh SOLIDWORKS reopens by desktop trial | Stephen316 | codex/trial-first-reopens → main |
| [#482](https://github.com/TryUniCAD/Kit/pull/482) | Cache unresolved catalogue stages and batch sealed reader replay | Stephen316 | codex/batched-failure-recovery → main |
| [#483](https://github.com/TryUniCAD/Kit/pull/483) | feat(research): resume catalogue captures from sealed groups | Stephen316 | codex/trial-group-checkpoints → main |
| [#484](https://github.com/TryUniCAD/Kit/pull/484) | feat(research): replay retained SOLIDWORKS catalogue archives offline | Stephen316 | codex/catalogue-offline-replay → main |
| [#485](https://github.com/TryUniCAD/Kit/pull/485) | perf(research): reuse native edge measurements and pinned writer decodes | Stephen316 | codex/trial-measurement-reuse → main |
| [#486](https://github.com/TryUniCAD/Kit/pull/486) | fix(cli): route desktop trials before catalogue preset defaults | Stephen316 | codex/trial-desktop-handoff → main |
| [#487](https://github.com/TryUniCAD/Kit/pull/487) | fix(research): wait safely for catalogue oracle ownership | Stephen316 | codex/catalogue-oracle-wait → main |
| [#488](https://github.com/TryUniCAD/Kit/pull/488) | fix(research): apply catalogue retry backoff | Stephen316 | codex/catalogue-retry-backoff → main |
| [#489](https://github.com/TryUniCAD/Kit/pull/489) | fix(research): preserve native build failures through document cleanup | Stephen316 | codex/catalogue-primary-failure → main |
| [#490](https://github.com/TryUniCAD/Kit/pull/490) | fix(research): serialize shared native open telemetry | Stephen316 | codex/catalogue-open-telemetry → main |
| [#495](https://github.com/TryUniCAD/Kit/pull/495) | feat(research): add bounded angle-distance chamfer catalogue builder | Stephen316 | codex/catalogue-chamfer-builder → main |
| [#497](https://github.com/TryUniCAD/Kit/pull/497) | fix(solidworks): omit fabricated chamfer termination metadata | Stephen316 | codex/catalogue-decoder-root-causes → main |
| [#498](https://github.com/TryUniCAD/Kit/pull/498) | feat(research): add bounded typed simple hole catalogue builder | Stephen316 | codex/catalogue-simple-hole-builder → main |
| [#499](https://github.com/TryUniCAD/Kit/pull/499) | feat(research): retain measured chamfer qualification composition | Stephen316 | codex/programme-chamfer-qualification → main |
| [#500](https://github.com/TryUniCAD/Kit/pull/500) | docs(research): prepare bounded chamfer semantic controls | Stephen316 | codex/chamfer-semantic-controls → main |
| [#504](https://github.com/TryUniCAD/Kit/pull/504) | docs: record matched solidworks desktop timing | Stephen316 | codex/fair-trial-comparison → main |
| [#505](https://github.com/TryUniCAD/Kit/pull/505) | research(solidworks): preserve grouped simple-hole decoder findings | Stephen316 | codex/simple-hole-decoder → main |
| [#506](https://github.com/TryUniCAD/Kit/pull/506) | Add qualification-only inward-shell catalogue builder | Stephen316 | codex/catalogue-inward-shell-builder → main |
| [#507](https://github.com/TryUniCAD/Kit/pull/507) | fix(research): retain pending work during sqlite contention | Stephen316 | codex/supervisor-native-pending-lock → main |
| [#509](https://github.com/TryUniCAD/Kit/pull/509) | feat(research): deliver bounded positive-x move controls | Stephen316 | codex/catalogue-move-body-delivery → main |
| [#511](https://github.com/TryUniCAD/Kit/pull/511) | fix(solidworks): preserve exact metric move coordinates | Stephen316 | codex/catalogue-move-metric-delivery → main |
| [#512](https://github.com/TryUniCAD/Kit/pull/512) | feat(research): qualify uniform origin scale-body controls | Stephen316 | codex/catalogue-scale-body-delivery → main |
| [#517](https://github.com/TryUniCAD/Kit/pull/517) | feat(research): add bounded inward neutral draft controls | Stephen316 | codex/catalogue-neutral-draft-delivery → main |
| [#518](https://github.com/TryUniCAD/Kit/pull/518) | fix(solidworks): read saved point-distance records and handles | Stephen316 | codex/catalogue-sketch-g2-decoder → main |
| [#520](https://github.com/TryUniCAD/Kit/pull/520) | fix(research): preserve first-phase primary failures | Stephen316 | codex/catalogue-first-primary-failure → main |
| [#521](https://github.com/TryUniCAD/Kit/pull/521) | research: add bounded unmerged mirror-body qualification | Stephen316 | codex/catalogue-mirror-body-builder → main |
| [#522](https://github.com/TryUniCAD/Kit/pull/522) | feat(research): group unresolved rules for Codex and offline replay | Stephen316 | feat/solidworks-codex-gap-replay → main |
| [#523](https://github.com/TryUniCAD/Kit/pull/523) | fix(research): prevent repeated SOLIDWORKS desktop trial failures | Stephen316 | codex/trial-pipeline-redesign → main |
| [#524](https://github.com/TryUniCAD/Kit/pull/524) | feat: run saved SOLIDWORKS repairs in the automated programme | Stephen316 | codex/solidworks-auto-repair → feat/solidworks-codex-gap-replay (stack parent #522) |
| [#525](https://github.com/TryUniCAD/Kit/pull/525) | docs: accept explicit merges from users with merge permission | Stephen316 | codex/merge-permission-guidance → main |
| [#526](https://github.com/TryUniCAD/Kit/pull/526) | feat: show expected and actual saved SOLIDWORKS failures to Codex | Stephen316 | codex/solidworks-failure-details → codex/solidworks-auto-repair (stack parent #524) |
| [#527](https://github.com/TryUniCAD/Kit/pull/527) | perf: cache and batch saved SOLIDWORKS repair checks | Stephen316 | codex/solidworks-replay-speed → codex/solidworks-failure-details (stack parent #526) |
| [#529](https://github.com/TryUniCAD/Kit/pull/529) | feat(research): consolidate catalogue lifecycle and recovery | Stephen316 | codex/catalogue-lifecycle-integration-20261205 → main |
| [#530](https://github.com/TryUniCAD/Kit/pull/530) | feat(research): integrate bounded catalogue builders | Stephen316 | codex/catalogue-builder-integration → main |
| [#531](https://github.com/TryUniCAD/Kit/pull/531) | docs: clarify normal pull request handoffs | Stephen316 | codex/normal-pr-handoffs → main |
| [#536](https://github.com/TryUniCAD/Kit/pull/536) | feat(research): consolidate remaining SOLIDWORKS research deliveries | Stephen316 | codex/remaining-research-consolidation → main |
| [#537](https://github.com/TryUniCAD/Kit/pull/537) | feat: optimise decoding research and reuse Fusion indexes | Stephen316 | codex/decoding-optimisations → main |
| [#538](https://github.com/TryUniCAD/Kit/pull/538) | feat(research): keep SOLIDWORKS capture ahead of AI repairs | Stephen316 | codex/solidworks-capture-priority → codex/remaining-research-consolidation (stack parent #536) |
| [#539](https://github.com/TryUniCAD/Kit/pull/539) | fix(research): recover native batch reports and isolate tooling repairs | Stephen316 | codex/solidworks-reader-recovery → codex/solidworks-capture-priority (stack parent #538) |
| [#540](https://github.com/TryUniCAD/Kit/pull/540) | fix(research): wait for shared repair ownership | Stephen316 | codex/shared-repair-wait → codex/solidworks-reader-recovery (stack parent #539) |
| [#541](https://github.com/TryUniCAD/Kit/pull/541) | feat(research): add a persistent typed tool investigator | Stephen316 | codex/research-investigator → codex/shared-repair-wait (stack parent #540) |
| [#542](https://github.com/TryUniCAD/Kit/pull/542) | feat(research): expose authenticated local loader queries | Stephen316 | codex/local-loader-evidence → main |
| [#543](https://github.com/TryUniCAD/Kit/pull/543) | feat(research): authenticate investigator loader queries | Stephen316 | codex/investigator-loader-integration → codex/research-investigator (stack parent #541) |
| [#544](https://github.com/TryUniCAD/Kit/pull/544) | feat(research): trace authenticated serializer owners | Stephen316 | codex/serializer-owner-chain → main |
| [#545](https://github.com/TryUniCAD/Kit/pull/545) | feat(research): expose authenticated retained owner evidence | Stephen316 | codex/investigator-operator-boundary → codex/investigator-loader-integration (stack parent #543) |
| [#546](https://github.com/TryUniCAD/Kit/pull/546) | feat(research): diagnose constrained sketch promotion boundary | Stephen316 | codex/sketch-state-contract → main |
| [#547](https://github.com/TryUniCAD/Kit/pull/547) | feat(research): register retained sketch identity readback | Stephen316 | codex/sketch-identity-executable → codex/sketch-state-contract (stack parent #546) |
| [#548](https://github.com/TryUniCAD/Kit/pull/548) | fix(research): retain investigator progress across upgrades | Stephen316 | codex/investigator-lifecycle-context → codex/investigator-operator-boundary (stack parent #545) |
| [#549](https://github.com/TryUniCAD/Kit/pull/549) | feat(research): register independent sketch creation order controls | Stephen316 | codex/sketch-creation-order-controls → codex/sketch-identity-executable (stack parent #547) |
| [#550](https://github.com/TryUniCAD/Kit/pull/550) | feat(research): correlate measured sketch identity observations | Stephen316 | codex/sketch-identity-correlation → codex/sketch-identity-executable (stack parent #547) |
| [#551](https://github.com/TryUniCAD/Kit/pull/551) | feat(research): capture explicit native sketch owner scope | Stephen316 | codex/native-sketch-owner-scope → codex/sketch-creation-order-controls (stack parent #549) |
| [#552](https://github.com/TryUniCAD/Kit/pull/552) | fix: default research workers to maximum capacity | Stephen316 | fix/max-default-workers → main |
| [#553](https://github.com/TryUniCAD/Kit/pull/553) | feat: run catalogue decoders in parallel by default | Stephen316 | feat/parallel-default-decoder → main |
| [#554](https://github.com/TryUniCAD/Kit/pull/554) | fix(research): acquire evidence before retrying saved repairs | Stephen316 | codex/automatic-evidence-retry → codex/investigator-lifecycle-context (stack parent #548) |
| [#555](https://github.com/TryUniCAD/Kit/pull/555) | feat: add live progress and streamline README | Stephen316 | codex/readme-live-progress → main |
| [#762](https://github.com/TryUniCAD/Kit/pull/762) | fix(ci): verify pinned csharp codeql bundle | Stephen316 | codex/csharp-codeql-bundle → main |
| [#763](https://github.com/TryUniCAD/Kit/pull/763) | feat(research): add offline gap investigation tools and part family audits | Stephen316 | codex/gap-tools-upstream → codex/fork-gap-integration (stack parent #757) |
| [#764](https://github.com/TryUniCAD/Kit/pull/764) | feat(solidworks): deliver reader and decoding code | Stephen316 | codex/reader-research-code → main |
| [#765](https://github.com/TryUniCAD/Kit/pull/765) | fix(review): review new pull requests independently of merge authority | jdharcourt | fix/review-eligibility-20261224-2115 → main |
| [#785](https://github.com/TryUniCAD/Kit/pull/785) | feat(research): add offline workers for the remaining gap decisions | Stephen316 | codex/gap-decision-workers → codex/reader-stop-windows (stack parent #779) |
| [#784](https://github.com/TryUniCAD/Kit/pull/784) | fix(research): repair the held SOLIDWORKS capture recipes | Stephen316 | codex/held-capture-recipes → codex/sw-owner-evidence (stack parent #749) |
| [#783](https://github.com/TryUniCAD/Kit/pull/783) | docs(research): add the SOLIDWORKS part automation plan | Stephen316 | codex/solidworks-automation-plan → main |
| [#782](https://github.com/TryUniCAD/Kit/pull/782) | research: validate the boss direction rule on 12 new captures | Stephen316 | codex/boss-direction-captures → codex/gap-tools-upstream (stack parent #763) |
| [#781](https://github.com/TryUniCAD/Kit/pull/781) | fix(research): limit repeated repair runs for each recipe | Stephen316 | codex/repair-recipe-limit → codex/sw-owner-evidence (stack parent #749) |
| [#779](https://github.com/TryUniCAD/Kit/pull/779) | fix(research): let the reader stop worker read intake parts | Stephen316 | codex/reader-stop-windows → codex/gap-tools-upstream (stack parent #763) |
| [#778](https://github.com/TryUniCAD/Kit/pull/778) | feat(research): record owned attachment diagnostics | Stephen316 | codex/attach-diagnostics → codex/sw-owner-evidence (stack parent #749) |
| [#776](https://github.com/TryUniCAD/Kit/pull/776) | feat(research): inference and repair modules (part 4 of 5) | Stephen316 | codex/owner-evidence-part-4 → codex/owner-evidence-part-3 (stack parent #775) |
| [#775](https://github.com/TryUniCAD/Kit/pull/775) | feat(research): recipe compiler, capture programs and inference tests (part 3 of 5) | Stephen316 | codex/owner-evidence-part-3 → codex/owner-evidence-part-2 (stack parent #774) |
| [#774](https://github.com/TryUniCAD/Kit/pull/774) | feat(research): owner evidence documentation and planning (part 2 of 5) | Stephen316 | codex/owner-evidence-part-2 → codex/owner-evidence-part-1 (stack parent #773) |
| [#773](https://github.com/TryUniCAD/Kit/pull/773) | feat(research): research records and repository guidance (part 1 of 5) | Stephen316 | codex/owner-evidence-part-1 → t3/research-stack-union (stack parent #600) |
| [#772](https://github.com/TryUniCAD/Kit/pull/772) | feat(research): SOLIDWORKS capture programs in C# (part 7 of 8) | Stephen316 | codex/research-stack-part-7 → main |
| [#771](https://github.com/TryUniCAD/Kit/pull/771) | feat(research): compare SOLIDWORKS recipe draft measurements (part 6 of 8) | Stephen316 | codex/research-stack-part-6 → main |
| [#770](https://github.com/TryUniCAD/Kit/pull/770) | feat(research): recipe drafts and operations tools (part 5 of 8) | Stephen316 | codex/research-stack-part-5 → main |
| [#769](https://github.com/TryUniCAD/Kit/pull/769) | feat(research): inference grid, capture and round-trip tools (part 4 of 8) | Stephen316 | codex/research-stack-part-4 → main |
| [#768](https://github.com/TryUniCAD/Kit/pull/768) | feat(research): research gotchas and acceptance evidence (part 3 of 8) | Stephen316 | codex/research-stack-part-3 → main |
| [#767](https://github.com/TryUniCAD/Kit/pull/767) | feat(research): research change records and acceptance evidence (part 2 of 8) | Stephen316 | codex/research-stack-part-2 → main |
| [#766](https://github.com/TryUniCAD/Kit/pull/766) | feat(research): reader, investigator and inference code (part 1 of 8) | Stephen316 | codex/research-stack-part-1 → main |
| [#786](https://github.com/TryUniCAD/Kit/pull/786) | feat(review): prepare ten concurrent reviewers and flag failed assessments | jdharcourt | feat/review-capacity-ten-20261225-1314 → main |
| [#939](https://github.com/TryUniCAD/Kit/pull/939) | fix(deps): bump actions/create-github-app-token from 3.4.0 to 3.5.0 | app/dependabot | dependabot/github_actions/actions/create-github-app-token-3.5.0 → main |
| [#938](https://github.com/TryUniCAD/Kit/pull/938) | fix: recheck frozen training membership at supervisor publication | Stephen316 | codex/recheck-custody-at-publication → codex/check-saved-qualification (stack parent #931) |
| [#937](https://github.com/TryUniCAD/Kit/pull/937) | fix: account for refused folder reads in retry comparisons | Stephen316 | codex/compare-refused-folder-inputs → codex/exercise-decision-comparison (stack parent #934) |
| [#936](https://github.com/TryUniCAD/Kit/pull/936) | feat: rehearse paired recovery with preserved exposure history | Stephen316 | codex/rehearse-paired-cutover → codex/pair-recovery-checkpoint (stack parent #921) |
| [#935](https://github.com/TryUniCAD/Kit/pull/935) | feat: hold writer sequence ownership through journal retention | Stephen316 | codex/compose-writer-owner-dispatch → codex/combine-writer-charge-preflight (stack parent #933) |
| [#934](https://github.com/TryUniCAD/Kit/pull/934) | test: exercise diagnostic comparison across subprocesses | Stephen316 | codex/exercise-decision-comparison → codex/compare-worker-decisions (stack parent #927) |
| [#933](https://github.com/TryUniCAD/Kit/pull/933) | feat: match six dispatch charges during writer journal preflight | Stephen316 | codex/combine-writer-charge-preflight → codex/reconcile-writer-dispatch-charges (stack parent #928) |
| [#932](https://github.com/TryUniCAD/Kit/pull/932) | feat: record typed midplane selectors in reader generation receipts | Stephen316 | codex/type-midplane-reader-selectors → codex/supervisor-wake-retry (stack parent #789) |
| [#931](https://github.com/TryUniCAD/Kit/pull/931) | feat: recheck current cohort evidence before supervisor publication | Stephen316 | codex/check-saved-qualification → codex/guard-sealed-cohort-resume (stack parent #919) |
| [#930](https://github.com/TryUniCAD/Kit/pull/930) | feat: bind training freeze and replay to the custodian inventory | Stephen316 | codex/bind-custodian-to-freeze → codex/check-training-locations (stack parent #920) |
| [#929](https://github.com/TryUniCAD/Kit/pull/929) | feat: retain decision worker inputs at scheduling time | Stephen316 | codex/retain-decision-worker-inputs → codex/compare-worker-decisions (stack parent #927) |
| [#928](https://github.com/TryUniCAD/Kit/pull/928) | feat: reconcile six owner charges against the retained writer journal | Stephen316 | codex/reconcile-writer-dispatch-charges → codex/recheck-writer-stop (stack parent #926) |
| [#927](https://github.com/TryUniCAD/Kit/pull/927) | feat: compare retained diagnostic decisions across worker revisions | Stephen316 | codex/compare-worker-decisions → codex/preserve-joined-folder-failures (stack parent #910) |
| [#926](https://github.com/TryUniCAD/Kit/pull/926) | fix: recheck writer stop state after charging and before observation | Stephen316 | codex/recheck-writer-stop → codex/replay-writer-expectations (stack parent #922) |
| [#925](https://github.com/TryUniCAD/Kit/pull/925) | feat: compile the reviewed depth path in the owned hole reader | Stephen316 | codex/compile-owned-depth-path → codex/describe-blind-hole-depth (stack parent #923) |
| [#924](https://github.com/TryUniCAD/Kit/pull/924) | feat: pin high effort to selected complex saved repair groups | Stephen316 | codex/opt-in-complex-repair → codex/preserve-joined-folder-failures (stack parent #910) |
| [#923](https://github.com/TryUniCAD/Kit/pull/923) | feat: freeze the typed blind hole depth source path | Stephen316 | codex/describe-blind-hole-depth → codex/check-training-locations (stack parent #920) |
| [#922](https://github.com/TryUniCAD/Kit/pull/922) | feat: derive writer admission from retained selector decisions | Stephen316 | codex/replay-writer-expectations → codex/account-writer-dispatches (stack parent #918) |
| [#921](https://github.com/TryUniCAD/Kit/pull/921) | feat: stage configuration and exposure backups from one checkpoint | Stephen316 | codex/pair-recovery-checkpoint → codex/backup-manifest-binding (stack parent #871) |
| [#920](https://github.com/TryUniCAD/Kit/pull/920) | feat: check training custody locations before freezing rules | Stephen316 | codex/check-training-locations → codex/bind-complete-readiness (stack parent #917) |
| [#919](https://github.com/TryUniCAD/Kit/pull/919) | fix: preserve sealed cohort history during owner recovery | Stephen316 | codex/guard-sealed-cohort-resume → codex/checkpoint-cohort-returns (stack parent #916) |
| [#918](https://github.com/TryUniCAD/Kit/pull/918) | feat: charge writer dispatches against a shared owner allowance | Stephen316 | codex/account-writer-dispatches → codex/bind-writer-owner-callback (stack parent #915) |
| [#917](https://github.com/TryUniCAD/Kit/pull/917) | feat: replay owner readiness against five independent digests | Stephen316 | codex/bind-complete-readiness → codex/assemble-pins-from-manifest (stack parent #912) |
| [#916](https://github.com/TryUniCAD/Kit/pull/916) | fix: checkpoint fresh catalogue returns before cohort promotion | Stephen316 | codex/checkpoint-cohort-returns → codex/verify-explicit-observations (stack parent #901) |
| [#915](https://github.com/TryUniCAD/Kit/pull/915) | feat: hold writer admission through observation acceptance | Stephen316 | codex/bind-writer-owner-callback → codex/accept-empty-writer-target (stack parent #913) |
| [#914](https://github.com/TryUniCAD/Kit/pull/914) | feat: check dispatch evidence during writer preflight | Stephen316 | codex/check-writer-journal-at-preflight → codex/verify-writer-dispatch (stack parent #907) |
| [#913](https://github.com/TryUniCAD/Kit/pull/913) | feat: accept a fresh writer directory reserved by the sequence runner | Stephen316 | codex/accept-empty-writer-target → codex/writer-dispatch-journal (stack parent #904) |
| [#912](https://github.com/TryUniCAD/Kit/pull/912) | feat: load large Windows observation lists from a pinned manifest | Stephen316 | codex/assemble-pins-from-manifest → codex/require-owner-pin-coverage (stack parent #911) |
| [#911](https://github.com/TryUniCAD/Kit/pull/911) | feat: require complete independently pinned observations in owner mode | Stephen316 | codex/require-owner-pin-coverage → codex/verify-explicit-observations (stack parent #901) |
| [#910](https://github.com/TryUniCAD/Kit/pull/910) | fix: retain failed source diagnostics in the joined folder worker | Stephen316 | codex/preserve-joined-folder-failures → codex/joint-folder-diagnostics (stack parent #892) |
| [#909](https://github.com/TryUniCAD/Kit/pull/909) | feat: check ranked field bindings against frozen owner metadata | Stephen316 | codex/bind-original-field → codex/join-field-originals (stack parent #900) |
| [#908](https://github.com/TryUniCAD/Kit/pull/908) | feat: summarize original field receipts and whole cohort regressions | Stephen316 | codex/original-retry-summary → codex/compare-original-retries (stack parent #905) |
| [#907](https://github.com/TryUniCAD/Kit/pull/907) | feat: verify all six writer dispatch intervals offline | Stephen316 | codex/verify-writer-dispatch → codex/writer-dispatch-journal (stack parent #904) |
| [#906](https://github.com/TryUniCAD/Kit/pull/906) | feat: compare decision worker tools against a pinned candidate revision | Stephen316 | codex/compare-decision-programs → codex/joint-folder-diagnostics (stack parent #892) |
| [#905](https://github.com/TryUniCAD/Kit/pull/905) | feat: compare ranked gaps across pinned original part retries | Stephen316 | codex/compare-original-retries → codex/join-field-originals (stack parent #900) |
| [#904](https://github.com/TryUniCAD/Kit/pull/904) | feat: journal six writer dispatches and retain interrupted starts | Stephen316 | codex/writer-dispatch-journal → codex/writer-attestation-prerequisites (stack parent #899) |
| [#903](https://github.com/TryUniCAD/Kit/pull/903) | feat: compare pinned qualified reads with original part metadata | Stephen316 | codex/verify-original-qualified-read → codex/join-field-originals (stack parent #900) |
| [#902](https://github.com/TryUniCAD/Kit/pull/902) | docs: show offline evidence on the SOLIDWORKS automation dashboard | Stephen316 | codex/automation-evidence-dashboard → main |
| [#901](https://github.com/TryUniCAD/Kit/pull/901) | Check explicitly supplied files against the frozen input inventory | Stephen316 | codex/verify-explicit-observations → codex/verify-metadata-readiness (stack parent #898) |
| [#900](https://github.com/TryUniCAD/Kit/pull/900) | Match field observations to ranked original parts by source hash | Stephen316 | codex/join-field-originals → codex/qualified-selection-recheck (stack parent #897) |
| [#899](https://github.com/TryUniCAD/Kit/pull/899) | Check six-phase writer evidence before owner attestation | Stephen316 | codex/writer-attestation-prerequisites → codex/writer-retained-replay (stack parent #895) |
| [#898](https://github.com/TryUniCAD/Kit/pull/898) | Check frozen verification metadata before reserving unseen cases | Stephen316 | codex/verify-metadata-readiness → codex/compare-exposure-backups (stack parent #890) |
| [#897](https://github.com/TryUniCAD/Kit/pull/897) | fix: recheck field selection and publish against stable exposure history | Stephen316 | codex/qualified-selection-recheck → codex/field-batch-sealed-replay (stack parent #888) |
| [#896](https://github.com/TryUniCAD/Kit/pull/896) | research: join direction settlement and scalar admission in the verdict publisher | Stephen316 | codex/integrate-direction-settlement → codex/seal-blind-admission (stack parent #889) |
| [#895](https://github.com/TryUniCAD/Kit/pull/895) | research: retain six-phase history through rebuilds and packing | Stephen316 | codex/writer-retained-replay → codex/offline-writer-sequence (stack parent #893) |
| [#894](https://github.com/TryUniCAD/Kit/pull/894) | Fix - Keep controller contention and lease probes with platform checks | Stephen316 | repair/controller-platform-checks → main |
| [#893](https://github.com/TryUniCAD/Kit/pull/893) | research: run six writer stages with a supplied offline adapter | Stephen316 | codex/offline-writer-sequence → codex/writer-proof-handoff (stack parent #891) |
| [#892](https://github.com/TryUniCAD/Kit/pull/892) | research: combine appearance and cut-list diagnostics on four training saves | Stephen316 | codex/joint-folder-diagnostics → codex/cut-list-xml-boundary (stack parent #886) |
| [#891](https://github.com/TryUniCAD/Kit/pull/891) | research: verify the complete writer decision history at handoff | Stephen316 | codex/writer-proof-handoff → codex/writer-sequence-proof (stack parent #885) |
| [#890](https://github.com/TryUniCAD/Kit/pull/890) | Compare pinned exposure backups for lost or reassigned validation history | Stephen316 | codex/compare-exposure-backups → codex/inspect-exposure-backup (stack parent #887) |
| [#889](https://github.com/TryUniCAD/Kit/pull/889) | Check completed validation history before blind rule admission | Stephen316 | codex/seal-blind-admission → codex/bind-qualified-replay (stack parent #883) |
| [#888](https://github.com/TryUniCAD/Kit/pull/888) | fix: require sealed qualification for field batches | Stephen316 | codex/field-batch-sealed-replay → codex/bind-qualified-replay (stack parent #883) |
| [#887](https://github.com/TryUniCAD/Kit/pull/887) | feat(research): inspect exposure backups offline | Stephen316 | codex/inspect-exposure-backup → codex/exposure-backup (stack parent #884) |
| [#886](https://github.com/TryUniCAD/Kit/pull/886) | Trace the cut-list XML boundary on sheet-metal manager retries | Stephen316 | codex/cut-list-xml-boundary → codex/config0-molength-diagnostic (stack parent #877) |
| [#885](https://github.com/TryUniCAD/Kit/pull/885) | Pin writer observation decisions across six offline stages | Stephen316 | codex/writer-sequence-proof → codex/writer-next-phase (stack parent #879) |
| [#884](https://github.com/TryUniCAD/Kit/pull/884) | Back up committed independent validation history with verified inventory | Stephen316 | codex/exposure-backup → codex/bind-qualified-replay (stack parent #883) |
| [#883](https://github.com/TryUniCAD/Kit/pull/883) | fix: require completed validation reports for qualified field reads | Stephen316 | codex/bind-qualified-replay → codex/retire-interrupted-projections (stack parent #882) |
| [#882](https://github.com/TryUniCAD/Kit/pull/882) | fix: exclude interrupted validation cases from projection retries | Stephen316 | codex/retire-interrupted-projections → codex/check-frozen-training (stack parent #880) |
| [#881](https://github.com/TryUniCAD/Kit/pull/881) | fix: publish independent rule reports atomically | Stephen316 | codex/independent-rules-publication → codex/gap-supervisor-live |
| [#880](https://github.com/TryUniCAD/Kit/pull/880) | fix: reject missing training exposure before independent validation | Stephen316 | codex/check-frozen-training → codex/gap-supervisor-live |
| [#879](https://github.com/TryUniCAD/Kit/pull/879) | feat: select the next writer observation offline | Stephen316 | codex/writer-next-phase → codex/offline-measurement-connector (stack parent #874) |
| [#878](https://github.com/TryUniCAD/Kit/pull/878) | fix: share direction split claims across Windows owners | Stephen316 | codex/direction-machine-claim → codex/offline-direction-profile-builder (stack parent #870) |
| [#877](https://github.com/TryUniCAD/Kit/pull/877) | feat(research): trace config length parameter trial | Stephen316 | codex/config0-molength-diagnostic → codex/manager-pair-diagnostic (stack parent #875) |
| [#876](https://github.com/TryUniCAD/Kit/pull/876) | Trace the single appearance row before sheet-metal manager pairs | Stephen316 | codex/manager-appearance-replay → codex/manager-pair-diagnostic (stack parent #875) |
| [#875](https://github.com/TryUniCAD/Kit/pull/875) | Trace sheet-metal manager pairs without promoting trial classes | Stephen316 | codex/manager-pair-diagnostic → codex/gap-supervisor-live |
| [#874](https://github.com/TryUniCAD/Kit/pull/874) | feat: normalize offline writer packing evidence | Stephen316 | codex/offline-measurement-connector → codex/offline-packing-rebuild (stack parent #872) |
| [#873](https://github.com/TryUniCAD/Kit/pull/873) | Recover single blind boss switches from the typed end in working reads | Stephen316 | codex/typed-blind-ice-boss → codex/gap-supervisor-live |
| [#872](https://github.com/TryUniCAD/Kit/pull/872) | feat: verify isolated writer rebuild evidence | Stephen316 | codex/offline-packing-rebuild → codex/verify-writer-custody-867 (stack parent #869) |
| [#871](https://github.com/TryUniCAD/Kit/pull/871) | feat: create pinned gap recovery backups | Stephen316 | codex/backup-manifest-binding → t3/offline-recovery-rehearsal (stack parent #865) |
| [#870](https://github.com/TryUniCAD/Kit/pull/870) | feat: prepare offline direction owner profiles | Stephen316 | codex/offline-direction-profile-builder → codex/direction-owner-readiness (stack parent #868) |
| [#869](https://github.com/TryUniCAD/Kit/pull/869) | fix: verify writer worker custody offline | Stephen316 | codex/verify-writer-custody-867 → t3/connect-writer-handoff (stack parent #867) |
| [#868](https://github.com/TryUniCAD/Kit/pull/868) | Restore the frozen direction plan and isolate verifier evidence | Stephen316 | codex/direction-owner-readiness → codex/gap-supervisor-live |
| [#867](https://github.com/TryUniCAD/Kit/pull/867) | fix: record encoder worker custody | Stephen316 | t3/connect-writer-handoff → codex/gap-supervisor-live |
| [#865](https://github.com/TryUniCAD/Kit/pull/865) | feat: rehearse offline configuration recovery | Stephen316 | t3/offline-recovery-rehearsal → codex/gap-supervisor-live |
| [#843](https://github.com/TryUniCAD/Kit/pull/843) | Submit pinned blind evidence before refreshing the working reader | Stephen316 | codex/intake-blind-evidence → codex/blind-verifier-bridge (stack parent #841) |
| [#841](https://github.com/TryUniCAD/Kit/pull/841) | feat: preflight blind rule verifier evidence | Stephen316 | codex/blind-verifier-bridge → codex/blind-rule-submission (stack parent #833) |
| [#834](https://github.com/TryUniCAD/Kit/pull/834) | Build measured writer requests offline | Stephen316 | codex/offline-writer-request → codex/writer-qualification-inputs (stack parent #826) |
| [#833](https://github.com/TryUniCAD/Kit/pull/833) | Submit pinned blind rules for reviewed intake | Stephen316 | codex/blind-rule-submission → codex/strict-reviewed-rules (stack parent #827) |
| [#827](https://github.com/TryUniCAD/Kit/pull/827) | feat(research): apply reviewed read rules to strict working parts | Stephen316 | codex/strict-reviewed-rules → codex/gap-supervisor-live |
| [#826](https://github.com/TryUniCAD/Kit/pull/826) | feat(research): pin measured part writer qualification inputs | Stephen316 | codex/writer-qualification-inputs → codex/bind-reader-stop-evidence (stack parent #820) |
| [#823](https://github.com/TryUniCAD/Kit/pull/823) | feat: add read-only gap rollout preflight | Stephen316 | codex/gap-rollout-preflight → codex/gap-supervisor-live |
| [#820](https://github.com/TryUniCAD/Kit/pull/820) | feat(research): bind reader stop locations to frozen repair sources | Stephen316 | codex/bind-reader-stop-evidence → codex/gap-supervisor-live |
| [#811](https://github.com/TryUniCAD/Kit/pull/811) | feat(solidworks): write a circle boss from the reader field definitions | Stephen316 | codex/solidworks-part-writer → main |
| [#804](https://github.com/TryUniCAD/Kit/pull/804) | feat(solidworks): read the saved merge, consume and twist choices | Stephen316 | codex/choice-settings-reader → codex/reader-stop-fixes-two (stack parent #802) |
| [#802](https://github.com/TryUniCAD/Kit/pull/802) | feat(solidworks): read saved sketch shapes, solid tools, datums and surfaces | Stephen316 | codex/reader-stop-fixes-two → codex/partial-structure-reader (stack parent #797) |
| [#797](https://github.com/TryUniCAD/Kit/pull/797) | feat(solidworks): read 3D sketches, parabolas, curve points and pattern relations | Stephen316 | codex/partial-structure-reader → main |
| [#795](https://github.com/TryUniCAD/Kit/pull/795) | feat(research): send eligible gaps through the repair dispatcher within a call budget | Stephen316 | codex/gap-model-link → codex/supervisor-wake-retry (stack parent #789) |
| [#789](https://github.com/TryUniCAD/Kit/pull/789) | fix(research): repeat a failed gap wake and wait for open reports | Stephen316 | codex/supervisor-wake-retry → codex/gap-decision-workers (stack parent #785) |
| [#787](https://github.com/TryUniCAD/Kit/pull/787) | feat(solidworks): read saved threads and helices and correct sketch links | Stephen316 | codex/reader-stop-fixes → main |
| [#940](https://github.com/TryUniCAD/Kit/pull/940) | feat(cli): round trip measured SOLIDWORKS parts through Kit JSON | fyoz | codex/solidworks-interchange-01a2bd93 → main |
| [#941](https://github.com/TryUniCAD/Kit/pull/941) | test(cli): prove measured SOLIDWORKS edit and restore outcomes | fyoz | codex/solidworks-edit-proof-01a2bd93 → main |
| [#958](https://github.com/TryUniCAD/Kit/pull/958) | feat: preview training ownership changes on a verified exposure copy | Stephen316 | codex/preview-training-impact → codex/bind-custodian-to-freeze (stack parent #930) |
| [#949](https://github.com/TryUniCAD/Kit/pull/949) | fix(cli): verify format discovery and report read-only aliases accurately | jdharcourt | feat/b01-adapter-report-20261228-74314c → main |
| [#951](https://github.com/TryUniCAD/Kit/pull/951) | test(packaging): verify first use from an installed Kit wheel | jdharcourt | feat/b11-installed-first-use-20261228-68d13714 → main |
| [#957](https://github.com/TryUniCAD/Kit/pull/957) | Refactor - Share body face validation | Stephen316 | refactor/share-body-face-validation → main |
| [#956](https://github.com/TryUniCAD/Kit/pull/956) | Compare typed Fusion ACT records with retained storage | jdharcourt | feat/b08-fusion-act-extent-20261228-f0aeee → main |
| [#947](https://github.com/TryUniCAD/Kit/pull/947) | Fix - Deliver catalogue recipe and recovery dependencies with their tests | Stephen316 | repair/catalogue-recipe-dependencies → main |
| [#954](https://github.com/TryUniCAD/Kit/pull/954) | feat: pin one offline folder job without changing its ranking | Stephen316 | codex/pin-one-folder-attempt → codex/retain-class-setup-stops (stack parent #946) |
| [#950](https://github.com/TryUniCAD/Kit/pull/950) | fix(cli): guide safe retries after destination refusals | jdharcourt | fix/b10-cli-destination-recovery-20261228-1928 → main |
| [#952](https://github.com/TryUniCAD/Kit/pull/952) | feat: compare scalar archive history with frozen training | Stephen316 | codex/compare-scalar-training → codex/bind-custodian-to-freeze (stack parent #930) |
| [#948](https://github.com/TryUniCAD/Kit/pull/948) | feat: distinguish changed folder refusals from changed findings | Stephen316 | codex/report-refusal-changes → codex/compare-refused-folder-inputs (stack parent #937) |
| [#945](https://github.com/TryUniCAD/Kit/pull/945) | feat: record optional manager diagnostics for refused folder reads | Stephen316 | codex/report-folder-manager-stops → codex/verify-record-class-agreement (stack parent #944) |
| [#946](https://github.com/TryUniCAD/Kit/pull/946) | feat: retain the first configuration stop when class setup fails | Stephen316 | codex/retain-class-setup-stops → codex/report-folder-manager-stops (stack parent #945) |
| [#944](https://github.com/TryUniCAD/Kit/pull/944) | fix: require typed ownership and a common schema in class decisions | Stephen316 | codex/verify-record-class-agreement → codex/retain-decision-worker-inputs (stack parent #929) |
| [#942](https://github.com/TryUniCAD/Kit/pull/942) | fix: retain observation inputs and bound Windows pin reads | Stephen316 | codex/check-observation-boundaries → codex/assemble-pins-from-manifest (stack parent #912) |
| [#943](https://github.com/TryUniCAD/Kit/pull/943) | feat(research): verify sealed P04 cut readbacks against paired archives | jdharcourt | feat/paired-evidence-admission-20261228-d8feb8 → main |
| [#607](https://github.com/TryUniCAD/Kit/pull/607) | feat: consolidate readme progress and repository banner | Stephen316 | t3/readme-progress-banner → main |
| [#558](https://github.com/TryUniCAD/Kit/pull/558) | Docs - Add UniCAD repository banner | Stephen316 | docs/unicad-repository-banner → main |
| [#959](https://github.com/TryUniCAD/Kit/pull/959) | Chore - Compress planner research snapshot | Stephen316 | chore/compress-planner-snapshot → codex/consolidate-reader-research (stack parent #612) |
| [#960](https://github.com/TryUniCAD/Kit/pull/960) | docs: report measured CAD reader progress and reconcile project deliveries | jdharcourt | fix/readme-progress-20261228-ee8f304 → main |
| [#556](https://github.com/TryUniCAD/Kit/pull/556) | feat: synchronize decoder workflow categories in projects | Stephen316 | feat/project-decoder-statuses → main |
| [#557](https://github.com/TryUniCAD/Kit/pull/557) | fix: reject incomplete decoder runtimes before dispatch | Stephen316 | fix/runtime-metadata-preflight → codex/automatic-evidence-retry (stack parent #554) |
| [#559](https://github.com/TryUniCAD/Kit/pull/559) | feat(research): retain solidworks startup diagnostics | Stephen316 | codex/solidworks-startup-observability → main |
| [#560](https://github.com/TryUniCAD/Kit/pull/560) | fix(solidworks): admit structurally empty property owners | Stephen316 | codex/solidworks-empty-property-owner → main |
| [#605](https://github.com/TryUniCAD/Kit/pull/605) | docs(re): map the default timeline records behind the unresolved decode gap | Stephen316 | codex/default-timeline-records → main |
| [#968](https://github.com/TryUniCAD/Kit/pull/968) | docs: define supported vendor versions and file types for B01 | jdharcourt | feat/b01-version-scope-207bb54 → main |
| [#965](https://github.com/TryUniCAD/Kit/pull/965) | research: verify six-role synthetic packing against stock accounting | Stephen316 | codex/verify-stock-packing → main |
| [#963](https://github.com/TryUniCAD/Kit/pull/963) | fix: carry frozen scalar history through automatic batch replay | Stephen316 | codex/guard-batch-history → codex/exclude-scalar-saves (stack parent #961) |
| [#967](https://github.com/TryUniCAD/Kit/pull/967) | Retain reopened sheet-metal and flat-pattern owner IDs in diagnostic exports | Stephen316 | codex/flat-pattern-owner-export → codex/retain-decision-worker-inputs (stack parent #929) |
| [#966](https://github.com/TryUniCAD/Kit/pull/966) | fix(solidworks): bind inherited environment names to configuration spans | Stephen316 | t3/bind-inherited-environment → main |
| [#964](https://github.com/TryUniCAD/Kit/pull/964) | fix: reject changed training before cohort preparation | Stephen316 | codex/check-cohort-history → codex/exclude-scalar-saves (stack parent #961) |
| [#962](https://github.com/TryUniCAD/Kit/pull/962) | Chore - Compress planner research snapshot | Stephen316 | chore/compress-planner-snapshot-main → main |
| [#961](https://github.com/TryUniCAD/Kit/pull/961) | feat: bind scalar save exclusions to independent verification | Stephen316 | codex/exclude-scalar-saves → codex/compare-scalar-training (stack parent #952) |
| [#969](https://github.com/TryUniCAD/Kit/pull/969) | Trace Fusion ACT storage and validate historical mirror layouts | jdharcourt | feat/b08-fusion-mirror-20261230-207bb5 → main |
| [#970](https://github.com/TryUniCAD/Kit/pull/970) | fix(cli): guide first conversion, inspection and safe retries | jdharcourt | feat/b10-b11-user-evaluation-20261230-e64d → main |
| [#971](https://github.com/TryUniCAD/Kit/pull/971) | feat(research): verify paired cut support and seal separate Windows Fusion evidence | jdharcourt | feat/b02-paired-evidence-20261230-7b58bd94 → main |
| [#972](https://github.com/TryUniCAD/Kit/pull/972) | Feat - Qualify composed designs and replay affected CAD cases | Stephen316 | codex/kit-selective-qualification → codex/supervisor-wake-retry (stack parent #789) |
| [#974](https://github.com/TryUniCAD/Kit/pull/974) | Fix - Report supervisor state and check the full gap cycle | Stephen316 | codex/report-unattended-cycle → codex/supervisor-wake-retry (stack parent #789) |
| [#975](https://github.com/TryUniCAD/Kit/pull/975) | feat(solidworks): write six more part features from the reader field definitions | Stephen316 | codex/solidworks-part-writer-2 → main |
| [#976](https://github.com/TryUniCAD/Kit/pull/976) | feat(convert): round trip every generated solidworks part family through kit json | Stephen316 | codex/prove-parametric-conversion → main |
| [#978](https://github.com/TryUniCAD/Kit/pull/978) | Fix - Deliver offline sketch checks with their required helpers | Stephen316 | codex/sketch-evidence-766 → main |
| [#979](https://github.com/TryUniCAD/Kit/pull/979) | feat(sdk): round trip measured solidworks parts through kit json | fyoz | codex/sw-interchange-01a2d14d → main |
| [#980](https://github.com/TryUniCAD/Kit/pull/980) | docs(research): record solidworks part writer packets and failed startup controls | fyoz | codex/sw-native47-01a2d14d → main |
| [#981](https://github.com/TryUniCAD/Kit/pull/981) | feat(solidworks): preserve part display precision and unit system on read | fyoz | codex/sw-display-units-01a2d14d → main |
| [#982](https://github.com/TryUniCAD/Kit/pull/982) | feat(sdk): write measured solidworks parts from typed documents | fyoz | codex/sw-document-write-01a2d14d → main |
| [#983](https://github.com/TryUniCAD/Kit/pull/983) | feat(solidworks): preserve standalone rectangle origin dependencies | fyoz | codex/sw-sketch-origin-01a2d14d → main |
| [#984](https://github.com/TryUniCAD/Kit/pull/984) | fix(solidworks): resolve assembly parts by referenced configuration | fyoz | codex/sw-assembly-config-01a2d14d → main |
| [#985](https://github.com/TryUniCAD/Kit/pull/985) | fix(research): retain SOLIDWORKS part edits and verify reopened bytes | fyoz | codex/sw-retain-measurements-01a2d14d → main |
| [#986](https://github.com/TryUniCAD/Kit/pull/986) | fix(solidworks): resolve nested mate owners across duplicate component names | fyoz | codex/sw-nested-mates-01a2d14d → main |
| [#987](https://github.com/TryUniCAD/Kit/pull/987) | Extend measured SOLIDWORKS part interchange and driving edits to the Python SDK | fyoz | codex/sw-generated-sdk-01a2d14d → main |
| [#988](https://github.com/TryUniCAD/Kit/pull/988) | Reproduce classic compression for measured SOLIDWORKS part interchange | fyoz | codex/sw-classic-deflate-01a2d14d → main |
| [#989](https://github.com/TryUniCAD/Kit/pull/989) | Reproduce measured SOLIDWORKS quick compression on stock zlib | fyoz | codex/sw-quick-deflate-01a2d14d → codex/sw-classic-deflate-01a2d14d (stack parent #988) |
| [#990](https://github.com/TryUniCAD/Kit/pull/990) | Link and release measured SOLIDWORKS boss depth equations | fyoz | codex/sw-depth-equation-01a2d14d → codex/sw-quick-deflate-01a2d14d (stack parent #989) |
| [#991](https://github.com/TryUniCAD/Kit/pull/991) | Edit generated SOLIDWORKS distance chamfers through the SDK | fyoz | codex/sw-chamfer-edit-01a2d14d → codex/sw-depth-equation-01a2d14d (stack parent #990) |
| [#992](https://github.com/TryUniCAD/Kit/pull/992) | Edit generated SOLIDWORKS circle and full ellipse profiles in the SDK | fyoz | codex/sw-conic-edits-01a2d14d → codex/sw-chamfer-edit-01a2d14d (stack parent #991) |
| [#993](https://github.com/TryUniCAD/Kit/pull/993) | Read generated SOLIDWORKS circle and full ellipse bosses as solids | fyoz | codex/sw-conic-solids-01a2d14d → codex/sw-conic-edits-01a2d14d (stack parent #992) |
| [#994](https://github.com/TryUniCAD/Kit/pull/994) | Read generated SOLIDWORKS sized and chamfered blocks as solids | fyoz | codex/sw-block-solids-01a2d14d → codex/sw-conic-solids-01a2d14d (stack parent #993) |
| [#995](https://github.com/TryUniCAD/Kit/pull/995) | Derive a solid and mass for generated SOLIDWORKS quarter-arc sweeps | fyoz | codex/sw-sweep-solid-01a2d14d → codex/sw-block-solids-01a2d14d (stack parent #994) |
| [#996](https://github.com/TryUniCAD/Kit/pull/996) | Read both solids of a generated SOLIDWORKS selected stock cut | fyoz | codex/sw-stock-solids-01a2d14d → codex/sw-sweep-solid-01a2d14d (stack parent #995) |
| [#997](https://github.com/TryUniCAD/Kit/pull/997) | Preserve surface area on generated SOLIDWORKS prisms | fyoz | codex/sw-prism-surface-01a2d14d → codex/sw-stock-solids-01a2d14d (stack parent #996) |
| [#998](https://github.com/TryUniCAD/Kit/pull/998) | Read a generated SOLIDWORKS inward open shell as one solid | fyoz | codex/sw-shell-solid-01a2d14d → codex/sw-prism-surface-01a2d14d (stack parent #997) |
| [#999](https://github.com/TryUniCAD/Kit/pull/999) | Preview rebuilt SOLIDWORKS solids from editable Kit part dimensions | fyoz | codex/sw-part-edit-geometry-01a2d14d → codex/sw-shell-solid-01a2d14d (stack parent #998) |
| [#1000](https://github.com/TryUniCAD/Kit/pull/1000) | Preserve SOLIDWORKS assembly occurrence IDs when display names overlap | fyoz | codex/sw-assembly-occurrence-paths-01a2d14d → main |
| [#1001](https://github.com/TryUniCAD/Kit/pull/1001) | Bind SOLIDWORKS nested mates to the linked assembly revision and isolate failed sources | fyoz | codex/sw-nested-mate-sources-01a2d14d → main |
| [#1002](https://github.com/TryUniCAD/Kit/pull/1002) | feat(solidworks): inspect saved drawing sheets and view references | fyoz | codex/sw-drawing-inspection-01a2d14d → main |
| [#1003](https://github.com/TryUniCAD/Kit/pull/1003) | feat(solidworks): isolate ellipse and sized rectangle writers for review | Stephen316 | codex/sized-ellipse-writer → main |
| [#1004](https://github.com/TryUniCAD/Kit/pull/1004) | Prepare generated SOLIDWORKS revolutions with the shared archive layouts | fyoz | codex/sw-shared-revolve-01a2d14d → codex/sw-part-edit-geometry-01a2d14d (stack parent #999) |
| [#1005](https://github.com/TryUniCAD/Kit/pull/1005) | Fix - Reuse scoped Automator evidence | Stephen316 | fix/automator-evidence-reuse → main |
| [#1006](https://github.com/TryUniCAD/Kit/pull/1006) | Read generated SOLIDWORKS revolutions on their actual sketch planes | fyoz | codex/sw-revolve-solids-01a2d14d → codex/sw-shared-revolve-01a2d14d (stack parent #1004) |
| [#1007](https://github.com/TryUniCAD/Kit/pull/1007) | Edit and preview the driving angle of a generated SOLIDWORKS revolution | fyoz | codex/sw-revolve-preview-01a2d14d → codex/sw-revolve-solids-01a2d14d (stack parent #1006) |
| [#1008](https://github.com/TryUniCAD/Kit/pull/1008) | Feat - Select affected Automator cases and reuse comparisons | Stephen316 | fix/automator-affected-cases-main → main |
| [#1009](https://github.com/TryUniCAD/Kit/pull/1009) | Build offset planes and circular bosses on the shared SOLIDWORKS layout path | fyoz | codex/sw-shared-offset-01a2d14d → codex/sw-revolve-preview-01a2d14d (stack parent #1007) |
| [#1010](https://github.com/TryUniCAD/Kit/pull/1010) | Recover signed SOLIDWORKS offset planes and translated circular solids | fyoz | codex/sw-offset-solids-01a2d14d → codex/sw-shared-offset-01a2d14d (stack parent #1009) |
| [#1011](https://github.com/TryUniCAD/Kit/pull/1011) | feat(solidworks): edit offset planes and preview translated bosses | fyoz | codex/sw-offset-preview-01a2d14d → codex/sw-offset-solids-01a2d14d (stack parent #1010) |
| [#1012](https://github.com/TryUniCAD/Kit/pull/1012) | fix(planning): keep growing interchange records within review limits | fyoz | codex/sw-planning-inputs-01a2d14d → main |
| [#1013](https://github.com/TryUniCAD/Kit/pull/1013) | feat(solidworks): prepare capsule bosses with shared line and arc joins | fyoz | codex/sw-capsule-boss-01a2d14d → codex/sw-offset-preview-01a2d14d (stack parent #1011) |
| [#1014](https://github.com/TryUniCAD/Kit/pull/1014) | feat(solidworks): read closed capsule sketches and analytic boss solids | fyoz | codex/sw-capsule-read-01a2d14d → codex/sw-capsule-boss-01a2d14d (stack parent #1013) |
| [#1015](https://github.com/TryUniCAD/Kit/pull/1015) | feat(solidworks): edit and preview the driving depth on generated capsules | fyoz | codex/sw-capsule-edits-01a2d14d → codex/sw-capsule-read-01a2d14d (stack parent #1014) |
| [#1016](https://github.com/TryUniCAD/Kit/pull/1016) | feat(solidworks): prepare blind circular pockets on a generated boss | fyoz | codex/sw-shared-pocket-01a2d14d → codex/sw-capsule-edits-01a2d14d (stack parent #1015) |
| [#1017](https://github.com/TryUniCAD/Kit/pull/1017) | feat(solidworks): read blind pockets into editable designs and analytic solids | fyoz | codex/sw-pocket-solids-01a2d14d → codex/sw-shared-pocket-01a2d14d (stack parent #1016) |
| [#1018](https://github.com/TryUniCAD/Kit/pull/1018) | feat(solidworks): edit and preview generated blind pocket dimensions | fyoz | codex/sw-pocket-edits-01a2d14d → codex/sw-pocket-solids-01a2d14d (stack parent #1017) |
| [#1019](https://github.com/TryUniCAD/Kit/pull/1019) | feat(solidworks): verify drawing part references across views and sheets | fyoz | codex/sw-drawing-references-01a2d14d → main |
| [#1020](https://github.com/TryUniCAD/Kit/pull/1020) | fix(solidworks): isolate ambiguous nested mate paths during partial assembly reads | fyoz | codex/sw-nested-mate-paths-01a2d14d → main |
| [#1021](https://github.com/TryUniCAD/Kit/pull/1021) | feat(solidworks): prepare two joined rectangular bosses from editable sketches | fyoz | codex/sw-joined-boss-01a2d14d → main |
| [#1022](https://github.com/TryUniCAD/Kit/pull/1022) | feat(solidworks): read joined bosses as editable profiles and a connected solid | fyoz | codex/sw-joined-solids-01a2d14d → main |
| [#1023](https://github.com/TryUniCAD/Kit/pull/1023) | feat(solidworks): move and resize joined bosses with exact undo | fyoz | codex/sw-joined-edits-01a2d14d → main |
| [#1024](https://github.com/TryUniCAD/Kit/pull/1024) | feat(solidworks): resolve expanded assembly placements in root space | fyoz | codex/sw-assembly-placement-01a2d14d → main |
| [#1025](https://github.com/TryUniCAD/Kit/pull/1025) | feat(solidworks): prepare a finite Top and Right intersection axis on joined stock | fyoz | codex/sw-joined-axis-01a2d14d → main |
| [#1026](https://github.com/TryUniCAD/Kit/pull/1026) | fix(solidworks): require a unique component definition for cached meshes | fyoz | codex/sw-assembly-mesh-owners-01a2d14d → main |
| [#1027](https://github.com/TryUniCAD/Kit/pull/1027) | feat(solidworks): preserve drawing sheet indexes and saved property captions | fyoz | codex/sw-sheet-properties-01a2d14d → main |
| [#1028](https://github.com/TryUniCAD/Kit/pull/1028) | feat(solidworks): read literal note text from saved drawing keywords | fyoz | codex/sw-drawing-notes-01a2d14d → main |
| [#1029](https://github.com/TryUniCAD/Kit/pull/1029) | feat(solidworks): construct two named radii on one fixed sketch centre | fyoz | codex/sw-paired-radii-01a2d14d → main |
| [#1030](https://github.com/TryUniCAD/Kit/pull/1030) | feat(solidworks): read finite axes and their two ordered plane selections | fyoz | codex/sw-joined-axis-read-01a2d14d → main |
| [#1031](https://github.com/TryUniCAD/Kit/pull/1031) | feat(solidworks): prepare a fresh ring boss from two named radius drivers | fyoz | codex/sw-ring-boss-01a2d14d → codex/sw-paired-radii-01a2d14d (stack parent #1029) |
| [#1032](https://github.com/TryUniCAD/Kit/pull/1032) | feat(solidworks): read generated two-loop rings and reconstruct their solids | fyoz | codex/sw-ring-solids-01a2d14d → codex/sw-ring-boss-01a2d14d (stack parent #1031) |
| [#1033](https://github.com/TryUniCAD/Kit/pull/1033) | feat(solidworks): edit verified ring radii and blind depth with reversible solid previews | fyoz | codex/sw-ring-edits-01a2d14d → codex/sw-ring-solids-01a2d14d (stack parent #1032) |
| [#1034](https://github.com/TryUniCAD/Kit/pull/1034) | feat(solidworks): reconstruct blind and through simple holes on a selected upper face | fyoz | codex/sw-hole-solids-01a2d14d → codex/sw-pocket-solids-01a2d14d (stack parent #1017) |
| [#1035](https://github.com/TryUniCAD/Kit/pull/1035) | feat(solidworks): derive the angled display plane from a recovered finite axis | fyoz | codex/sw-hinge-plane-01a2d14d → main |
| [#1036](https://github.com/TryUniCAD/Kit/pull/1036) | feat(solidworks): keep finite reference axes attached when resizing joined bosses | fyoz | codex/sw-axis-edits-01a2d14d → main |
| [#1037](https://github.com/TryUniCAD/Kit/pull/1037) | feat(solidworks): read drawing view centres and independent saved scales | fyoz | codex/sw-view-placements-01a2d14d → main |
| [#1038](https://github.com/TryUniCAD/Kit/pull/1038) | feat(solidworks): inspect a saved drawing rotation and project model points | fyoz | codex/sw-single-view-orientation-01a2d14d → codex/sw-view-placements-01a2d14d (stack parent #1037) |
| [#1039](https://github.com/TryUniCAD/Kit/pull/1039) | feat(solidworks): read named drawing segments and project a single saved view | fyoz | codex/sw-saved-view-edges-01a2d14d → codex/sw-single-view-orientation-01a2d14d (stack parent #1038) |
| [#1040](https://github.com/TryUniCAD/Kit/pull/1040) | fix(solidworks): restore measured part JSON without opening the layout resource | fyoz | codex/sw-cold-process-01a2d14d → main |
| [#1041](https://github.com/TryUniCAD/Kit/pull/1041) | fix(solidworks): preserve saved fillet radii and surface parents | Stephen316 | codex/solidworks-saved-reader-main → main |
| [#1042](https://github.com/TryUniCAD/Kit/pull/1042) | docs: align automator diagram with scoped implementation evidence | Stephen316 | codex/automator-status-jan02 → main |
| [#1043](https://github.com/TryUniCAD/Kit/pull/1043) | feat(solidworks): preview straight slot sketches and solids from explicit dimensions | fyoz | codex/sw-straight-slot-01a2d14d → codex/sw-capsule-read-01a2d14d (stack parent #1014) |
| [#1044](https://github.com/TryUniCAD/Kit/pull/1044) | feat: assess whole-part evidence and report original gap closure | Stephen316 | codex/part-evidence-jan02 → codex/report-unattended-cycle (stack parent #974) |
| [#1045](https://github.com/TryUniCAD/Kit/pull/1045) | feat(solidworks): round trip straight slot dimensions and editable bodies through Kit JSON | fyoz | codex/sw-slot-document-01a2d14d → codex/sw-straight-slot-01a2d14d (stack parent #1043) |
| [#1046](https://github.com/TryUniCAD/Kit/pull/1046) | feat(solidworks): support four editable standalone slot sketch types | fyoz | codex/sw-slot-sketch-01a2d14d → codex/sw-slot-document-01a2d14d (stack parent #1045) |
| [#1047](https://github.com/TryUniCAD/Kit/pull/1047) | Feat - Learn numeric writer rules from field evidence | Stephen316 | codex/learn-writer-rules → codex/kit-selective-qualification (stack parent #972) |
| [#1048](https://github.com/TryUniCAD/Kit/pull/1048) | Feat - Infer native sketch programs and compile draft frame controls | Stephen316 | codex/compile-draft-captures → codex/part-evidence-jan02 (stack parent #1044) |
| [#1049](https://github.com/TryUniCAD/Kit/pull/1049) | Feat - Route missing primitives and incomplete controls through the gap queue | Stephen316 | codex/route-gap-controls → codex/compile-draft-captures (stack parent #1048) |
| [#1050](https://github.com/TryUniCAD/Kit/pull/1050) | Feat - Compile typed operation conditions for deterministic reader changes | Stephen316 | codex/typed-reader-conditions → codex/route-gap-controls (stack parent #1049) |
| [#1051](https://github.com/TryUniCAD/Kit/pull/1051) | Feat - Require every original part and body at final assessment | Stephen316 | codex/batch-part-evidence → codex/typed-reader-conditions (stack parent #1050) |
| [#1052](https://github.com/TryUniCAD/Kit/pull/1052) | Feat - Count verified original gaps once across the queue | Stephen316 | codex/verified-gap-counts → codex/batch-part-evidence (stack parent #1051) |
| [#1053](https://github.com/TryUniCAD/Kit/pull/1053) | Feat - Select authorized repair effort within call and unit budgets | Stephen316 | codex/gap-model-effort → codex/verified-gap-counts (stack parent #1052) |
| [#1054](https://github.com/TryUniCAD/Kit/pull/1054) | Feat - Run six native writer observations under pinned owner approval | Stephen316 | codex/live-writer-provider → codex/compose-writer-owner-dispatch (stack parent #935) |
| [#1056](https://github.com/TryUniCAD/Kit/pull/1056) | Feat - Run the trusted completion assessment when the gap queue drains | Stephen316 | codex/assess-queue-drain → codex/gap-model-effort (stack parent #1053) |
| [#1057](https://github.com/TryUniCAD/Kit/pull/1057) | Feat - Isolate interrupted sources across offline intake restarts | Stephen316 | codex/isolate-gap-intake → codex/assess-queue-drain (stack parent #1056) |
| [#1058](https://github.com/TryUniCAD/Kit/pull/1058) | Feat - Generate editable composed candidates in the SOLIDWORKS encoder | Stephen316 | codex/composed-writer-candidates → codex/solidworks-2026-native (stack parent #121) |
| [#1060](https://github.com/TryUniCAD/Kit/pull/1060) | Feat - Compile unfamiliar sections into signed solid captures | Stephen316 | codex/primitive-feature-captures → codex/isolate-gap-intake (stack parent #1057) |
| [#1061](https://github.com/TryUniCAD/Kit/pull/1061) | Docs - Show encoder learning and roadmap evidence on the automator diagram | Stephen316 | codex/automator-roadmap-map → codex/automator-status-jan02 (stack parent #1042) |
| [#1063](https://github.com/TryUniCAD/Kit/pull/1063) | Fix - Preserve experiments across unused builder changes | Stephen316 | codex/gap-route-custody → codex/primitive-feature-captures (stack parent #1060) |
| [#1064](https://github.com/TryUniCAD/Kit/pull/1064) | Test - Exercise both gap routes in the shared process suite | Stephen316 | codex/queue-route-suite → codex/gap-route-custody (stack parent #1063) |
