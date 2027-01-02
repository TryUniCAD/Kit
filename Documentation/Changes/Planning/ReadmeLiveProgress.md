# Live README feature progress

The README embeds separate SOLIDWORKS and Fusion progress bars using the UniCAD logo cyan `#6FE2FF`.
Each bar counts Not completed, Complete awaiting verification and Verified feature scopes.
Selecting a bar opens the feature list for each state.

The scheduled workflow fetches the organization project and publishes generated data to `progress-live`.
Routine updates require no README commits or PRs. Main remains protected by the normal delivery workflow.
The [tracking guide](../../Planning/ReadmeProgress.md) describes status mapping, evidence, credentials and manual refresh.

Only explicit Feature progress Complete counts as Complete awaiting verification.
Blank feature progress remains Not completed regardless of workflow status or legacy recorded markers.
Explicit feature verification requires revision-pinned evidence. Bounded children do not qualify parent features.
Counts cover tracked scopes, with equal weighting, and can change when the project inventory changes.
GitHub scheduling and image caches can delay freshness; each bar displays its successful fetch time.

## 28 December 2026 refresh

The [live export at 20:44 UTC](https://github.com/TryUniCAD/Kit/tree/a9f7b9fb1968415ed1bb8872f735cc4a94c55079) used the classifier from [main](https://github.com/TryUniCAD/Kit/tree/ee8f304e29e6ce2247515595f522b4470f054c26/re/automation/Planning/Progress).
The earlier figures counted workflow activity as completion. All 57 entries previously labeled Complete had workflow status In Progress.
The README now leads with [measured reader results](ReadmeCorpusEvidence.md). Expand Project status to see the charts.

| Format     | Tracked | Planned | In Progress | Blocked | Complete | Verified |
| ---------- | ------: | ------: | ----------: | ------: | -------: | -------: |
| SOLIDWORKS |     585 |     542 |          25 |      18 |        0 |        0 |
| Fusion     |     666 |     658 |           0 |       8 |        0 |        0 |

Planned, In Progress and Blocked are workflow states. Complete and Verified come from the separate feature field.
All 1,251 scopes remained in the Not completed segment. Two live reads agreed on scope identities, workflow states and feature classifications.

`ReadmeProgressRefresh` reconciled the ten December 27–28 deliveries to main through [#510](https://github.com/TryUniCAD/Kit/pull/510) and the related #513, #515 and #516 records.
The project readback confirmed eleven merged deliveries, one open delivery and one closed without merge.
The offset, hole and measured part CLI tasks are in Verification. Their parent features retain their own qualification requirements.
The [scheduled workflow](https://github.com/TryUniCAD/Kit/actions/runs/52294051773) still needs a project credential.

## README navigation

The README now groups installation, inspection, conversion, SDK use and research into one short entry point.
It retains the registered-format table, bounded writer limits, measurement requirements and output-preservation caution.
Repeated installation instructions, detailed research-tool tables, duplicate comparison procedures and the redundant architecture diagram were removed.
Detailed options remain in their maintained guides. Existing command shortcuts and SDK carrier-policy requirements remain visible.
Published SDK installation uses `uv add unicad-kit`, consistent with the getting-started guide.
Progress wording describes a configured refresh interval and links to setup blockers instead of claiming unattended updates are already running.

## Verification

Process coverage runs the generator and publisher as separate processes against project-response fixtures and a real local Git remote.
It covers the three categories, escaping, duplicate scopes, invalid evidence, empty inventories and preview publication refusal.
The tests are part of the existing complete merge-queue suite under `tests/Research/Planning/Progress/`.
The live export read all 5,027 project items on 2026-12-09.
The following historical counts used the superseded workflow-status fallback and do not reflect the corrected classification.
It counted SOLIDWORKS as 539 Not completed, 46 Complete and zero Verified scopes.
It counted Fusion as 655 Not completed, 11 Complete and zero Verified scopes.
The initial assets were published at [data revision 5cea2b59618378f04f4842365292d37f9bcff648](https://github.com/TryUniCAD/Kit/tree/5cea2b59618378f04f4842365292d37f9bcff648).
Both publicly fetched SVGs matched the generated SHA-256 hashes and were visually inspected.
The planning rebuild and freshness check, Black, Prettier and whitespace checks passed.
The README revision was checked against the CLI entry point, command guides, adapter references and existing API metadata assertions.
Its relative links and retained README contract strings were checked without executing CAD examples.
Process tests have not run locally, under the repository execution policy.
Current-head CI and configured review remain pending on [PR #555](https://github.com/TryUniCAD/Kit/pull/555).
The scheduled workflow requires the repository project-read secret before unattended refresh can succeed.
The initial review dispatch returned HTTP 422 because Actions was disabled for the repository.
Later pull request checks ran, but the progress workflow and credential still require verification.
See the [disabled Actions finding](../../Gotchas/Planning/DisabledProgressActions.md).
