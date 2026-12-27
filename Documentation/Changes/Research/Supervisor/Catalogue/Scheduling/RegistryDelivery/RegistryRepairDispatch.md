# Registry repair dispatch

The SOLIDWORKS registry qualification owner publishes repair tickets for held,
partial, exhausted, rejected and crashed recipes. A ticket records the configured
case, diagnostic, available traceback, evidence paths, retired ledger rows, capture
tool tree, owner commit and reader commit. If two recipes share an identified
failure class and helper or API member, the owner publishes one class ticket.
`Repairs/Classes.json` indexes the current tickets.

Use the Windows research Python environment with the repository's `pywin32`
dependency. Start the dispatcher and integrator in separate processes from an
authorized repair checkout.

```powershell
python -B re/automation/RepairDispatch.py --output D:/KitRuns/SW-AUTO-PIPELINE/Registry/g2 --agents 3
python -B re/automation/RepairIntegrate.py --output D:/KitRuns/SW-AUTO-PIPELINE/Registry/g2 --poll-seconds 15
```

The dispatcher uses a detached worktree per attempt. It starts with
`gpt-6.1-terra` at medium effort and uses `gpt-6.1-sol` for subsequent attempts.
The defaults are two attempts and 1,800 seconds per agent run. It checks for
at least 6 GiB of available physical memory before launch. The dispatcher
accepts a source-scoped repair after compiling the capture library and replaying
the retained SOLIDWORKS measurements against the pinned baseline and candidate.
It records the accepted commit on a local `repair/<ticket>` branch and writes
the evidence counts to `Repairs/Accepted.json`. Read `Repairs/Dispatch.log` for
model attempts, gate failures and integration results.

The integrator cherry-picks each accepted owner repair onto the owner branch
from the configured remote, compiles again and replays the checkers on the
combined revision. It publishes only by fast-forward and records the deployed commit and
recipes in `Repairs/Ready.json`. The owner retires each covered recipe once
on startup when its pinned checkout contains the repair. Tickets classified
as reader structure use the [reader repair route](RegistryReaderRepairRoute.md).
The retry remains
subject to the owner's configured capture allowance and batch admission.
Handoff and native capture are still owned by the registry operator.
[Automated feature discovery](RegistryFeatureDiscovery.md) uses available repair
agent slots to expand the part recipe registry.

## Limit for each recipe

A ticket identity includes its capture receipt and owner revision. A new capture
of the same failure therefore creates a new ticket with new attempts. To stop
this repetition, the dispatcher also counts repair runs for each recipe in
`Repairs/RecipeRuns.json`. After 16 runs it holds the recipe and records the hold
in `Repairs/Dispatch.log`. Change the limit with `--recipe-runs`.

Repairs sent from offline gaps use the same limit. They are counted in
`Repairs/GapRuns.json`. Both sides hold `Repairs/RecipeRuns.lock` while they check
and charge a run. A recipe without a row in `RecipeRuns.json` starts again from zero,
so removing its row also releases the runs that gaps have used.

The count returns to zero only when the recipe reaches a later stage than before,
in the order charge, capture, read, structure and learn. A class ticket that
contains a held recipe is split, so that only its other recipes run. Runs that the provider defers are
not counted. On first use, the dispatcher takes the counts from `Dispatch.log`.

To release a held recipe after new evidence, delete its entry from
`RecipeRuns.json`. The dispatcher reads the file again on its next poll.

Each model run leaves a [usage record](RepairUsageRecords.md) with its calls, tokens, cost and
outcome.

Offline checker replay and compilation establish repair eligibility. Native
recapture and qualification establish whether the repaired feature works.
The dispatcher and integrator do not start a SOLIDWORKS process.
For isolated verification, use a temporary registry and worktree directory,
pass a fake command as the last dispatcher option with `--agent-command`,
and point `RepairIntegrate.py --remote` at a local bare repository.

See the [automation register](../../../../../../Reference/Research/AutomationSteps.md#solidworks-registry-repair-dispatch)
for the scope and recorded verification.

## Verification

A Windows smoke run used 360 copied registry measurement files and seeded a
temporary ledger from two retained native rejection receipts. It copied that
ledger before invoking the owner retry code. `boundary-boss` and
`boundary-cut` produced one class ticket for
`SolidWorksCapture.LoftPairBuild`.

The fake agent introduced a checker regression on the first attempt. The
gate rejected it. The fallback made a one-file C# edit that compiled and
preserved all 360 replay outcomes, including 207 passing measurements.
The integrator repeated both gates and fast-forwarded a local bare remote to
`3f73a97df048624c2b63bfafb78a322894bb8840`. The owner queued both recipes
after reading that revision and archived their original rejected receipts.
A second ledger copy verified one-time recharging from orphaned and exhausted
states. The test stopped at the charge boundary before invoking native capture.

Repair commit subjects, evidence bodies and trailers are described in [Registry repair commit messages](RegistryRepairCommitMessages.md).

The limit for each recipe was checked on 24 December 2026 with copies of 30 live
tickets and a stand-in for the agent. The test replaced every ticket identity 20
times. The previous dispatcher started 1,258 runs. The new dispatcher started 272,
and no recipe exceeded 16 counted runs. The check also covered stage renewal,
movement between two stages, operator release, provider deferral
and a class ticket with one held recipe.

Repair admission also checks free disk space on the registry, repository, worktree, home and temporary volumes before starting new work. See [repair admission and deferral reporting](RepairFailsafes.md) for the reserve and logging behavior.
