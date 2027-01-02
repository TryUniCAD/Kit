ï»¿# Research stack consolidation

This integration combines the pinned heads of PRs #536, #538, #539, #540, #541, #543, #545, #548, #554, #557 and #561 on current main. It retains both investigator follow-up branches, including runtime metadata admission and SQLite contention recovery. The source branches and their historical evidence remain unchanged.

The investigator sparse checkout includes the runtime fingerprint metadata while retaining the later source-preparation custody and recovery implementation. Planning views must be regenerated from the combined register. Existing feature owners, qualification exits, failures and native acceptance blockers remain in their source records; consolidation does not establish CAD acceptance.

The initial GitHub Projects query was rate limited. Subsequent readback confirmed that the existing task cards for PRs #538, #539, #540, #541, #545 and #548 are In Review, and the #557 card is In Progress; each now includes PR #600 and its CodeQL blocker. Bounded queries found no verified task-card relationship for PRs #536, #543, #554 and #561. Their original PR bodies and owning registers retain replacement and unfinished-exit links; no project ownership is inferred. Current-head CI, configured review and merge-group acceptance remain outstanding.

The replacement is [PR #600](https://github.com/TryUniCAD/Kit/pull/600). A real interrupted source-preparation fixture exposed missing required runtime metadata; the fixture now includes both tracked metadata files without relaxing runtime admission. [Gotcha](../../../Gotchas/Research/Investigator/SourcePreparationFixtureMetadata.md).

On the working tree based on `e7dfc8f0b04883ea301cc8666d26380420c7c0fd`, the Python 3.14 source-preparation recovery smoke passed after the fixture repair. The runtime metadata process acceptance, planning freshness check, vendor binary path guard and independent SQLite admission and commit probes also passed. Earlier source-preparation attempts failed on Python 3.13 supervision requirements and then on missing fixture metadata; neither failure is treated as a pass. Full current-head CI and native qualification remain pending.

The first hosted collection and path checks found duplicate process-module basenames and six overflowing documentation directories. The affected source modules now have unique names, newly added documentation is grouped into focused directories with links updated, and the full-tree path policy passes. The native startup helper imports its fixture from the defining module; the focused Mypy check passes. Full hosted checks remain required.

The [planning input gotcha](../../../Gotchas/Research/Planning/CanonicalPlanningInputBytes.md) records canonical byte generation. The unchanged trusted base generator reproduced all 15 changed planning outputs before and after local commit `a809a292c2c747c7353329dc7b330b8b3b2b5754`; all four changed input hashes matched committed blobs. This is reconstruction evidence, not full source review.

The C# CodeQL scan at `1f8a660ca6abb1c095f89c4c030c6d009fc91fc9` reported 584 blocking findings at 38 paths identical to base. The [evidence record](../../../../re/automation/Acceptance/ResearchStackUnion/CsharpCodeqlEvidence.json) preserves rule counts, blob identities, the retained SARIF digest and the hosted artifact. The findings remain blocking and require assessment; unchanged paths do not establish safety. The Python path finding in the fixture was repaired by comparing the requested output to the fixed owned destination without opening an argument-derived path. Real provider processes accepted the owned destination and rejected an outside destination.

At `894fec718729a8e8d6c610512ae2932b670df068`, hosted Python CodeQL, path preflight, steering and reviewer process compatibility passed. C# CodeQL and its dependent aggregate remained failed; this does not establish safety or approval. The generated-budget process cases passed locally at code-identical `99c783c8fce49c3ea6632c528fd3843a8bebd732` in 142.77 seconds.

The combined runtime preflight also exposed missing metadata in the disposable native programme startup fixture. Its shared fixture placeholders restore seven existing startup, revision-control and exhausted-work process scenarios without changing admission behavior. [Gotcha](../../../Gotchas/Research/Investigator/ProgrammeNativeFixtureMetadata.md).

The inherited forge snapshot had dropped historical provenance fields from 31 baseline pull request observations. Their exact earlier rows and six additional changed-state observations are retained through the existing `PreviousObservation` structure, including PR #121's nested history, while refreshed current rows and statuses remain unchanged. [Planning gotcha](../../../Gotchas/Research/Planning/ForgeRefreshHistoricalObservations.md).

Four shared planning tasks also lost baseline provenance fields in the inherited consolidation. Their missing fields are restored additively; all refreshed values remain unchanged, and their earlier exit text remains in the existing linked research record. This reconciles preserved history without claiming those tasks or mutating their remote cards. The resulting `Links.json` exceeds the reviewer collector's 160,000-byte source limit, so complete source coverage and generated-view review remain subject to the actual configured reviewer outcome; no budget limit was changed.

The hosted reviewer process fixture exhausted its old padding target after planning history was preserved. The bounded fixture adjustment requires actual budget pressure and preserves the 900,000-byte budget and completeness checks. [Budget fixture gotcha](../../../Gotchas/Review/Planning/PlanningBudgetFixturePressure.md).

An automatic documentation merge inserted incomplete older selector and activation fragments into the accepted CodeQL change record. The record is restored to the exact accepted base blob; no workflow, selector or security gate changed. [Merge gotcha](../../../Gotchas/Git/OverlappingDocumentationMergeArtifacts.md).

The historical schema-1 cache proof mutates its supplied source root without restoration. Its pinned bytes remain unchanged; use the documented schema-2 process on a marked private source copy. [Historical proof gotcha](../../../Gotchas/Research/Offline/HistoricalStageProofMutatesRoot.md).

The standalone configured capture's partial class was missing its catalogue program and owner compile sources. Both capture implementations also indexed an empty native section while formatting its rejection. The [capture closure repair](SectionMeasurementClosure.md) restores the compile sources and validates the section before access; existing native receipts remain bound to their historical source revisions.

## Scope inspection update

The consolidation review inspected the public reader and CLI changes, historical merge resolutions, investigator and capture/recovery orchestration, the changed research process fixtures, and the source-bound replay and refusal scripts. All 170 changed JSON blobs parsed, all 16 CAD controls matched their source manifests, and the 188 audited historical evidence blobs matched their recorded source hashes. These checks do not establish native conversion acceptance or prove uninspected semantics.

Fresh bounded source readback confirmed all eleven source PRs were open under Stephen316 with their pinned heads unchanged, and each pinned tip remained an ancestor. All eleven source PRs were subsequently closed unmerged with explicit replacement comments and source-body traceability; their source branches remain intact. The #554 controller directories retain their source-tip code apart from the identified metadata integration, fixture repair and saved-mode routing repair. The #561 transaction and contention paths retain their source-tip blobs. Source PR body reconciliation retains the historical investigator and lifecycle observations in the owning register. Filtered project readback subsequently identified the existing #545 retained-owner and #557 runtime-metadata cards and linked this replacement while preserving their prior records. Further independent research and test semantic inspection and the four unmapped source-parent relationships (#536, #543, #554 and #561) remain open; source closure does not establish approval or acceptance.

## Research delivery consolidation

### Scope

[PR #600](https://github.com/TryUniCAD/Kit/pull/600) combines the listed research deliveries using merge commits and preserves the original source histories, task owners, evidence, and unresolved acceptance conditions. The source branches remain in place. PR #94's programme ownership and the separate reader and operations deliveries remain distinct.

This union includes retained capture, decoding, investigation, catalogue authoring, readback, static loader, and sketch research. The integration reconciles native startup evidence with standby process capture, safety-preserving cleanup, authenticated evidence binding, assembly inputs, edit comparisons, and generated planning sources. It does not establish CAD conversion or native acceptance.

### Source inventory

The following heads were observed through the GitHub REST API on 2026-12-17 and were all verified as ancestors of local commit `b21b170923c4e61ec4bb23e0e72e8906468a31ad`. This is a revision-bound local ancestry observation; publication and any subsequent source closure require a fresh remote readback. #747 and #748 were already merged to their source base.

| Source PR | Observed source head | State at inventory |
| --- | --- | --- |
| [#599](https://github.com/TryUniCAD/Kit/pull/599) | `fe1a4d6fdb3517228ab7fb7e41eb4969b64d7852` | Open at inventory |
| [#601](https://github.com/TryUniCAD/Kit/pull/601) | `5472526141539535a26fd1fa86499efd92f70c1d` | Open at inventory |
| [#603](https://github.com/TryUniCAD/Kit/pull/603) | `920aac41523a6d70992e9904e066c989d02b05cb` | Open at inventory |
| [#608](https://github.com/TryUniCAD/Kit/pull/608) | `e5ebd79785f6c69e2b1571a6472aa7b3673120d1` | Open at inventory |
| [#614](https://github.com/TryUniCAD/Kit/pull/614) | `989a5e8c40f95115ae20e369920b22dc6e36bf90` | Open at inventory |
| [#615](https://github.com/TryUniCAD/Kit/pull/615) | `4d5b51fbf7c42c9fe95a717599c3e501494a53e8` | Open at inventory |
| [#616](https://github.com/TryUniCAD/Kit/pull/616) | `f9d7b65175080387cd6a7ef9ed76b34eca3471ed` | Open at inventory |
| [#620](https://github.com/TryUniCAD/Kit/pull/620) | `e8db5434012d9cf5c4a6469ae99b6150e7be8a6a` | Open at inventory |
| [#621](https://github.com/TryUniCAD/Kit/pull/621) | `0ef0ea7012278ac3eca662669a71324d3eede747` | Open at inventory |
| [#622](https://github.com/TryUniCAD/Kit/pull/622) | `6727116863e4cb25de5636ccb44ea04d0470d94b` | Open at inventory |
| [#624](https://github.com/TryUniCAD/Kit/pull/624) | `9796019f7dddef0bda4adc9b88f21813c5762118` | Open at inventory |
| [#628](https://github.com/TryUniCAD/Kit/pull/628) | `2fe318b57343ecf99ea5c034c3b1f3a1800020b1` | Open at inventory |
| [#629](https://github.com/TryUniCAD/Kit/pull/629) | `f739871880fde1ef431faed19a83120cab7ac9f8` | Open at inventory |
| [#630](https://github.com/TryUniCAD/Kit/pull/630) | `8f0791af904722ea151b4bd0e23b6fb444d2c6b9` | Open at inventory |
| [#632](https://github.com/TryUniCAD/Kit/pull/632) | `517411b4720bb6e45eca0926dae5682d1db1cba9` | Open at inventory |
| [#636](https://github.com/TryUniCAD/Kit/pull/636) | `e9d298e8e1d53e44deb0ab4eb3b7f08cfa4a7d76` | Open at inventory |
| [#639](https://github.com/TryUniCAD/Kit/pull/639) | `36f35fa45cfe6ce0d65702d09873fd58b0371ff0` | Open at inventory |
| [#640](https://github.com/TryUniCAD/Kit/pull/640) | `72496073dbecbd0c4f279257a52e6cf48c641fa2` | Open at inventory |
| [#641](https://github.com/TryUniCAD/Kit/pull/641) | `8562a2fbdcfbdc646469a6ae1f3f872c197fadf6` | Open at inventory |
| [#642](https://github.com/TryUniCAD/Kit/pull/642) | `4d94975256bef1ef94981eedd5c541fd7d69f54d` | Open at inventory |
| [#643](https://github.com/TryUniCAD/Kit/pull/643) | `f336665b163eb1f28090d6436c1aa3c98e74cbe4` | Open at inventory |
| [#644](https://github.com/TryUniCAD/Kit/pull/644) | `6e81dbe9f5a319bd156baeacb0477a9af8ce2f3a` | Open at inventory |
| [#645](https://github.com/TryUniCAD/Kit/pull/645) | `2181d839ea53d4ad5c144de1901d1da6ce2c0f76` | Open at inventory |
| [#646](https://github.com/TryUniCAD/Kit/pull/646) | `d292767b52c1e2cec60db21ba4caeaf81e57a3ec` | Open at inventory |
| [#647](https://github.com/TryUniCAD/Kit/pull/647) | `a5c57762067c03dd03383a6b28984ffa1154f6f1` | Open at inventory |
| [#648](https://github.com/TryUniCAD/Kit/pull/648) | `6b799337cee58640a03cefd00b44c60764b996b1` | Open at inventory |
| [#649](https://github.com/TryUniCAD/Kit/pull/649) | `ae51f1d915bc43a5d88a06e465a853c0a1c3ffd0` | Open at inventory |
| [#650](https://github.com/TryUniCAD/Kit/pull/650) | `782b56b043449e02feb41b659246c108f7ab48ab` | Open at inventory |
| [#651](https://github.com/TryUniCAD/Kit/pull/651) | `e1c1767a6e132fd71bdf19e9f515abdfbdf42e99` | Open at inventory |
| [#652](https://github.com/TryUniCAD/Kit/pull/652) | `53534bdeeae96f651c225d1a930c56d6f49d4932` | Open at inventory |
| [#653](https://github.com/TryUniCAD/Kit/pull/653) | `9b85cab40aee21cc0565127e44352662ab29ae31` | Open at inventory |
| [#654](https://github.com/TryUniCAD/Kit/pull/654) | `96d27e490578248136da2a778651bec342483ad4` | Open at inventory |
| [#655](https://github.com/TryUniCAD/Kit/pull/655) | `a68c9f3b4e700495596940003ac437cea95048cb` | Open at inventory |
| [#656](https://github.com/TryUniCAD/Kit/pull/656) | `dcc078a6fe2dd734762d3354d32d145d05c58d93` | Open at inventory |
| [#657](https://github.com/TryUniCAD/Kit/pull/657) | `0a9d44c44050ad212409368cd71b2205f09b8bff` | Open at inventory |
| [#658](https://github.com/TryUniCAD/Kit/pull/658) | `35954ded9ffb88d8bb28ae14cee16a484c5cb899` | Open at inventory |
| [#659](https://github.com/TryUniCAD/Kit/pull/659) | `e6f0959f93286507dbe687a89ccab652448fb58b` | Open at inventory |
| [#660](https://github.com/TryUniCAD/Kit/pull/660) | `ce6d25ae26199582170b11134699f1a682a5bda7` | Open at inventory |
| [#661](https://github.com/TryUniCAD/Kit/pull/661) | `6a1cce34d352844f96c2ba3fc13264e57463747e` | Open at inventory |
| [#662](https://github.com/TryUniCAD/Kit/pull/662) | `d59fa37661f293fa56916de27b58d6162fabe28d` | Open at inventory |
| [#663](https://github.com/TryUniCAD/Kit/pull/663) | `2cdb98c367588b35ad4c211311c0bc1803bc4d95` | Open at inventory |
| [#664](https://github.com/TryUniCAD/Kit/pull/664) | `d2d8bcc6f444272ccc1f9b4f38e83b397297d076` | Open at inventory |
| [#665](https://github.com/TryUniCAD/Kit/pull/665) | `bc6cfe46627172514da0bace9fc6bd4f11e634d3` | Open at inventory |
| [#666](https://github.com/TryUniCAD/Kit/pull/666) | `7b9dec8d4486036d74a3db78d3ade3570942c666` | Open at inventory |
| [#667](https://github.com/TryUniCAD/Kit/pull/667) | `4e7745dd1d3672450af9cb49f0981e34a581d4f7` | Open at inventory |
| [#668](https://github.com/TryUniCAD/Kit/pull/668) | `edb449193e4498c6a749d29a7f733b78dc10a734` | Open at inventory |
| [#669](https://github.com/TryUniCAD/Kit/pull/669) | `6c0a5f024b38d7c48f05f265b3d8fc627760b1cb` | Open at inventory |
| [#670](https://github.com/TryUniCAD/Kit/pull/670) | `d6a9a961dc372cef42a210ba45300949962a5188` | Open at inventory |
| [#676](https://github.com/TryUniCAD/Kit/pull/676) | `1aa5a40634d7d00342927a88bde1572adfe99692` | Open at inventory |
| [#677](https://github.com/TryUniCAD/Kit/pull/677) | `e34a975116b9febb834709e0818e15f4203e557c` | Open at inventory |
| [#678](https://github.com/TryUniCAD/Kit/pull/678) | `c48687d4676ff1e807e065b084e0b78f8dee77e3` | Open at inventory |
| [#679](https://github.com/TryUniCAD/Kit/pull/679) | `967d2ba37d3dfdb5f68f321d54fe45f5525ca926` | Open at inventory |
| [#680](https://github.com/TryUniCAD/Kit/pull/680) | `4007f6049c6f78b0c94000450620e2c01c232c40` | Open at inventory |
| [#689](https://github.com/TryUniCAD/Kit/pull/689) | `555ba2dce621b797be3214acedb29bfb0ffef90d` | Open at inventory |
| [#690](https://github.com/TryUniCAD/Kit/pull/690) | `a7d14a43cbcbc419583169819f9fb4c5f92e1208` | Open at inventory |
| [#691](https://github.com/TryUniCAD/Kit/pull/691) | `f2cb506c0b016d154a83d25d8006f1bca856d607` | Open at inventory |
| [#692](https://github.com/TryUniCAD/Kit/pull/692) | `b2cfab58920a4066b246b0be37046338c48b69ed` | Open at inventory |
| [#693](https://github.com/TryUniCAD/Kit/pull/693) | `cb603742c17caf8a1a4ceab7a77f4bdaa6c0103d` | Open at inventory |
| [#695](https://github.com/TryUniCAD/Kit/pull/695) | `aeccd708818bce5b566d24926e7d8e5df073d6c1` | Open at inventory |
| [#696](https://github.com/TryUniCAD/Kit/pull/696) | `89dc52a2871c6b070a71b7ed58fea652f102ec29` | Open at inventory |
| [#697](https://github.com/TryUniCAD/Kit/pull/697) | `68adf6bfb55e0474930feb811d4184443fc33596` | Open at inventory |
| [#698](https://github.com/TryUniCAD/Kit/pull/698) | `5cb95c84e85fb84f9e3d6a011f9669c4a3e53c8f` | Open at inventory |
| [#699](https://github.com/TryUniCAD/Kit/pull/699) | `68afa2a114c964a6f59a77b7ff27547126753c2e` | Open at inventory |
| [#700](https://github.com/TryUniCAD/Kit/pull/700) | `a30eab1f328c334f57fba9c30327002cad36cf6c` | Open at inventory |
| [#701](https://github.com/TryUniCAD/Kit/pull/701) | `c98a497e678f23b9295f9f646863a69ceff62296` | Open at inventory |
| [#702](https://github.com/TryUniCAD/Kit/pull/702) | `007ea5800d3c2156d681ebd8bea07d8830623c70` | Open at inventory |
| [#714](https://github.com/TryUniCAD/Kit/pull/714) | `e53a34823208c4575580f30d75f101ab346ab4b2` | Open at inventory |
| [#726](https://github.com/TryUniCAD/Kit/pull/726) | `02f0e4fc4ac3d65b3c09e83c46306a071bbb5f37` | Open at inventory |
| [#727](https://github.com/TryUniCAD/Kit/pull/727) | `3cce314b32e6b631ba4c02b9efa5cd02079eb039` | Open at inventory |
| [#730](https://github.com/TryUniCAD/Kit/pull/730) | `8ee88fd8fa8692090836352e57ad9e1fb54df418` | Open at inventory |
| [#731](https://github.com/TryUniCAD/Kit/pull/731) | `4aa8e6b39a446587a5c2679806f4ac22d1053166` | Open at inventory |
| [#734](https://github.com/TryUniCAD/Kit/pull/734) | `327d97e365af833a25cd0b2de7cf6929f2ec9923` | Open at inventory |
| [#736](https://github.com/TryUniCAD/Kit/pull/736) | `4a94f9bd4617b329b67d00611cad93fc5571845e` | Open at inventory |
| [#739](https://github.com/TryUniCAD/Kit/pull/739) | `e1629114e56891af65626f111e18c68971e79adc` | Open at inventory |
| [#740](https://github.com/TryUniCAD/Kit/pull/740) | `c6b46517092079f5ffb264aaa385acf5f29730fb` | Open at inventory |
| [#741](https://github.com/TryUniCAD/Kit/pull/741) | `e9d3be2449c32bae5dac06bed3e655fcffc3ae2a` | Open at inventory |
| [#742](https://github.com/TryUniCAD/Kit/pull/742) | `213c13e9ba9978c2713322df6649934223091a36` | Open at inventory |
| [#743](https://github.com/TryUniCAD/Kit/pull/743) | `d28c8fc6c3e8bee8033051fe7464e61e6ca7e7ba` | Open at inventory |
| [#744](https://github.com/TryUniCAD/Kit/pull/744) | `611d2d4a3e3333b7f29134cbccf1a9b918cd3bf2` | Open at inventory |
| [#745](https://github.com/TryUniCAD/Kit/pull/745) | `023db176484c84883fb4c38ddc2a2d78012031a4` | Open at inventory |
| [#746](https://github.com/TryUniCAD/Kit/pull/746) | `2ec2674ca4b10f9bf8a12857348a022c796d6fc3` | Open at inventory |
| [#747](https://github.com/TryUniCAD/Kit/pull/747) | `48d6103c9a446318538f8aaad1e44c8feb18ee6d` | Merged to source base |
| [#748](https://github.com/TryUniCAD/Kit/pull/748) | `4f7fa2518e93ce41b1c2aab7862938be45042f63` | Merged to source base |

The [standby startup stream gotcha](../../../Gotchas/Research/Supervisor/CaptureGuard/StandbyStartupStreamLocation.md) records the source location and incomplete-stream handling.

### Verification and remaining work

The local union's changed Python files passed syntax parsing on Python 3.14.6. Planning views were regenerated from the reconciled sources, and the complete outgoing diff passed Git whitespace checks. These mechanical checks do not prove integration behavior.

Local integration, end-to-end, native, CI, review, and merge-queue acceptance were not run for this consolidation. The original task exits and evidence remain required. Live project synchronization could not be completed because the project GraphQL API was rate limited; the affected owning records and delivery links require a later verified project update.

After publication, all 81 formerly open source PRs were closed with exact-head replacement comments and verified closed-state responses. Their branches and original evidence remain. PR #746 advanced during cleanup; its source head `2ec2674ca4b10f9bf8a12857348a022c796d6fc3` was verified as an ancestor of accepted replacement head `dcbfe1b93e344486972b54c893f802b5cf6be7df` before its closure. #747 and #748 were already merged to their source base.

<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

## Remaining SOLIDWORKS research consolidation

The remaining catalogue, decoder, saved-file replay, qualification evidence and reader/writer controller branches overlap already merged lifecycle and builder stacks. This integration puts their outstanding contributions on current main in one reviewable delivery, preserving all 26 exact source heads and original evidence.

The [source union](../../../../re/automation/Acceptance/RemainingResearch/SourceUnion.md) records each pinned source, byte-identical historical evidence, preserved planning metadata and conflict-resolution boundaries. Source PRs may close as superseded only after the published replacement is read back and their pinned heads still match. Source branches remain intact. This is consolidation into a pending PR, not completion of native or conversion acceptance.

Use the existing research CLI and standing authorization profiles. No model request, native CAD process, workflow/protection setting, qualification threshold or production support boundary is changed by the consolidation procedure. Fusion, reviewer infrastructure, policy deliveries and the older native-writer stack remain separately owned.

Combined verification includes SDK reads, real CLI/controller processes, saved replay and refusal cases. Windows-only native process/corpus checks require their original target environment. Historical timing and native results do not qualify this new composition. Current-head CI, configured review and full merge-queue acceptance remain independent requirements.

Task A08-RemainingResearch is owned by Stephen316 / Codex /root on codex/remaining-research-consolidation. Live project synchronization is blocked by credential scope; the broader token request was rejected by automatic approval review. No remote project update is claimed.

Combined check at `a1844563571a27c18f20f100c713a1c32c526967`: 81 passed, 12 capability skips and two failures. The repair-provider fixture failure was an exact-path alias comparison on macOS and is corrected by resolving the same output path; the [temporary-path gotcha](../../../Gotchas/Research/Testing/TemporaryPathAliases.md) records it. The deterministic carrier inference remains blocked because measured available memory (3.77 GB) is below the unchanged 4 GiB supervisor reserve. No reserve, qualification gate or assertion was weakened. Windows native acceptance and hosted CI/review remain required.

Published replacement: [PR #536](https://github.com/TryUniCAD/Kit/pull/536). All 26 originals were read back closed as superseded after unchanged-head and published-ancestry verification. Their branches remain intact. The saved-file repair selection and generated-budget checks pass all six cases; the final public-reader and capture-exit selection passes all ten. Scoped steering passes 76 Python files using the unchanged migration baseline. Pinned Pyright 1.1.414 reports zero errors and zero warnings, with three existing unrecognized configuration settings. The remaining carrier-inference check is blocked by the unchanged 4 GiB memory reserve; no broader acceptance is claimed.
