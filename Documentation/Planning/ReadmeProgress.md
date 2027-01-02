# README feature progress

The README leads with a dated [offline reader replay](../Changes/Planning/ReadmeCorpusEvidence.md). Refresh the table only after rerunning the scoreboard and checking the input identities. Record any corpus changes before comparing runs. The scheduled job updates only the project charts.

Expand **Project status** for one three-part bar per format.
The cyan `#6FE2FF` comes from the [UniCAD organization logo](https://avatars.githubusercontent.com/u/345442090?v=4).
Neutral grey means not completed. Patterned pale cyan means complete. Solid cyan means verified.
Every segment also has a label, count and percentage.

## Status rules

The live source is [project 1](https://github.com/orgs/TryUniCAD/projects/1).
Only non-archived items with `Scope type` equal to `Decoding scope` enter the denominator.
The `Area` must be `SOLIDWORKS` or `Fusion`, with the corresponding stable scope prefix.
Parent milestones, research tasks and delivery PRs do not add extra feature counts.
Identical duplicate scopes count once. Conflicting duplicates stop publication.

Use the optional `Feature progress` field to record these states:

| Value         | Meaning                                                                                         | Required evidence                                                                         |
| ------------- | ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Not completed | Feature implementation remains unfinished.                                                      | Preserve its owning register and blockers.                                                |
| Complete      | Implementation is finished, including a feature still In Progress while verification continues. | Record the implemented boundary in its owning register.                                   |
| Verified      | The entire tracked feature scope meets its acceptance requirements.                             | `Verification evidence` must link to a report at a full 40-character repository revision. |

The verification URL must have the form `https://github.com/TryUniCAD/Kit/blob/COMMIT/REPORT`.
The report must cover the entire claimed feature and all applicable [CAD success criteria](../Reference/Operations/CadSuccessCriteria.md).
The generator validates the link's shape. The responsible verifier must review the report's substance.
It does not run CAD acceptance or establish acceptance from a project label.

When `Feature progress` is blank, the feature remains Not completed regardless of native workflow status or legacy recorded status.
Only an explicit Complete value counts implementation as complete; Verified additionally requires revision-pinned evidence.
An explicit Not completed value takes precedence over historical completion metadata.
Done records a bounded workflow exit and does not by itself complete or verify a feature.
Bounded completed children do not complete their parent feature.

## Refresh and hosting

The [README feature progress workflow](https://github.com/TryUniCAD/Kit/actions/workflows/ReadmeProgress.yml) is scheduled every 15 minutes and supports manual dispatch.
It reads every project item page before generating either bar.
It publishes only four data files to the separate `progress-live` branch.
The README embeds fixed raw image URLs, so refreshes do not change main or open PRs.
Selecting a bar opens the feature lists grouped by state.

The images show the successful fetch time. Scheduling and GitHub image caching can delay updates.
On inaccessible, truncated, conflicting or invalid input, publication stops and retains the previous successful snapshot.
Check the timestamp and workflow outcome before relying on old counts.
Archived features are excluded; the denominator can change as the tracked inventory changes.
Each scope has equal weight. Percentages do not measure implementation effort or universal vendor support.

## Configure automation

GitHub Actions must be enabled for the repository.
The [December 28 run](https://github.com/TryUniCAD/Kit/actions/runs/52294051773) stopped before reading the project because the project credential was missing.
A manual export uses the operator's access and does not restore scheduled updates.

Add the repository Actions secret `PROGRESS_PROJECT_TOKEN` with read access to the organization project.
A classic token needs `read:project`; grant only additional permissions needed for the project's visibility.
The workflow's normal repository token writes the data branch; the project credential does not publish code.
Do not store a credential in repository files or a remote URL.

After configuring the secret, run `README feature progress` from `main` and inspect both published image timestamps.
No Pages site, separate hosting service or README update PR is required for subsequent refreshes.

For a local live export with an already authenticated project-reading `gh` session:

```sh
uv run --no-project --python 3.14 python re/automation/Planning/Progress/Build.py --output OUTPUT
```

Choose a new output directory. `--snapshot FILE` accepts an exported project response for process verification.
Snapshot images are labeled Preview snapshot. The publisher rejects preview output.

See the [change record](../Changes/Planning/ReadmeLiveProgress.md), [credential gotcha](../Gotchas/Planning/ReadmeProgressCredentials.md), and [disabled Actions finding](../Gotchas/Planning/DisabledProgressActions.md).
