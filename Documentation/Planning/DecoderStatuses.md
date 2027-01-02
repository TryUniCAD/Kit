# Decoder project categories

## Purpose

Use the native project Status field to distinguish workflow progress from CAD qualification.
The decoder updates its feature cards automatically during `kit run` and saved-run resume.
The project assignment does not start a worker.

| Category     | Meaning                                                                 |
| ------------ | ----------------------------------------------------------------------- |
| Planned      | Unstarted inventory or proposed work                                    |
| Todo         | Queued or explicitly available bounded work                             |
| In Progress  | Current decoder work or an explicit bounded claim                       |
| Blocked      | Missing evidence, unavailable resources, failure, pause or prerequisite |
| Verification | Completed decoder jobs or implementation awaiting qualification         |
| In Review    | An open delivery awaiting review, CI or queue acceptance                |
| Tracking     | An unfinished parent milestone                                          |
| Needs Triage | Historical activity or an unknown state requiring fresh evidence        |
| Cancelled    | Cancelled, superseded or closed without merging                         |
| Done         | An evidenced bounded exit, with ownership history retained              |

Completed decoding never sets a feature Done.
Progress consumers must use the explicit categories instead of treating In Progress as completed decoding.
Keep capture, decoding, semantic qualification, writing and native acceptance as separate obligations.
An active parent uses Tracking while its bounded children have their own statuses.

## Before you start

Use a checkout containing this change and authenticate `gh` with access to the recorded project.
The repository project identity comes from `Documentation/Planning/Project.json`.
If additional credentials are necessary, request them through the private credential tool.
Never paste credentials into chat or repository files.

The default uses the existing `gh` authentication.
`KIT_PROJECT_TOKEN_FILE` can identify a private credential file.
Set `KIT_PROJECT_SYNC=0` to disable project publication for an intentionally offline run.
These settings do not change decoder execution or research acceptance criteria.

## Reconcile the existing project

1. Preview the historical-card migration:

   ```sh
   uv run --locked python re/automation/Planning/StatusSync.py --audit /tmp/KitStatusPreview.json
   ```

2. Inspect the audit, then repeat with `--apply` for the authorized migration.
3. Keep the audit outside the checkout.

The migration preserves Done cards, assignees and draft bodies.
It refreshes delivery states from GitHub before classifying PR cards.
It rechecks item timestamps before writing and reports concurrent changes instead of overwriting them.
The historical unstarted option becomes Planned, preserving its option identity and existing assignments.
A separate Todo option represents queued or available work.
Unconfirmed historical active claims become Needs Triage.
The migration does not infer a feature owner's current activity from an old PR author.
Interrupted migrations can continue with `--resume` and the same external audit path.
Every remaining item is rechecked before a resumed write.

## Automatic decoder updates

The catalogue command observes its existing plan, submission receipts and read-only controller ledger every 30 seconds.
Running jobs select In Progress.
Waiting evidence, application failures and paused work select Blocked.
Queued jobs select Todo.
Completed jobs select Verification.
The final observation runs when the catalogue invocation exits.
Unfinished running jobs then require triage.

The observer records the run directory, source revision, plan hash, stage and job identities.
`Decoder state` and `Decoder evidence` retain this context in the project.
Existing Done cards remain unchanged.
Publication does not replace Agent, Runner, Assignees, dates, manual descriptions or recorded acceptance evidence.
Concurrent local runs retain active status while another live observation still has running work.

## If synchronization fails

The decoder continues independent work.
`ProjectStatusPending.json` retains the latest desired states in its run directory.
`ProjectStatusSync.json` records a successful readback and its exact observation.
Compare these observations before reporting synchronization as current.
An older successful receipt does not prove that a later update succeeded.

Restore project access and resume the run to retry automatically.
To retry publication without executing jobs, use the saved-run command:

```sh
uv run --locked python re/automation/Planning/StatusSync.py --run /tmp/KitDecoderRun --audit /tmp/KitDecoderStatus.json --apply
```

Unknown or unimported scope IDs remain explicit synchronization failures.
Other imported scopes can still synchronize independently.
The command never creates inferred feature cards.
Project writes share the existing project writer lease.
The local index under `~/.cache/Kit/Projects/` contains public identifiers and coordination metadata, without credentials.
Remove an obsolete index to request a fresh project scan.

## Delivery record

Task `ProjectDecoderStatuses` is owned by Stephen316 through T3 Code Codex `/root`.
The branch is `feat/project-decoder-statuses`.
Delivery is [PR #556](https://github.com/TryUniCAD/Kit/pull/556).
The project item is `PVTI_lADOFJcHKs4BtfoKzhP7Lps`.
Dependencies are the existing planning importer, catalogue ledger and GitHub project access.
The exit requires verified migration, preserved ownership, process coverage, and current-revision CI and review.
Live migration is applied. CI and configured review are blocked because repository Actions is disabled.
The changed checkout must be used for subsequent decoder invocations after delivery is accepted.
No native CAD acceptance or production support boundary changes.

## Related information

- [Agent planning workflow](AgentWorkflow.md)
- [Project planning](README.md)
- [Category change record](../Changes/Planning/DecoderProjectCategories.md)
- [Option identity gotcha](../Gotchas/Planning/ProjectStatusOptionIdentity.md)
