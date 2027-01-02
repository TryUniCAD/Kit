# Send gaps to the repair dispatcher

The offline gap supervisor can now send an eligible gap to the existing repair
dispatcher and return the result to the same gap. It is off by default.

## Behavior

`SuperviseResearch.py` starts `GapModelRepair.py` when its settings contain
`gap_repairs`. Each pass handles at most one gap:

1. It [waits for new reader investigations](ReaderInvestigationDispatch.md) before export.
   It exports a ticket with `GapRepairLink.py`.
2. It runs `RepairDispatch.py --once` for one attempt.
3. It collects the result into the gap's `repair-result.json`. `GapProgress.json`
   shows that result with the gap, and the gap stays open.

- One gap and evidence state gets one ticket. A restart, a repeated wake or a changed
  worker does not create another.
- A result does not approve itself. The dispatcher's checks decide, and an accepted
  repair still needs a replay on the original parts.
- A pass starts nothing while the gap stop marker, the registry's `PauseRepairs.json`
  or a provider retry hold exists. The stop marker also ends a running repair, with the
  model process below it.
- A recipe is held after 16 runs, counted over the registry and all gap repairs. The
  registry keeps the gap runs in `Repairs/GapRuns.json`. Both sides check and charge
  under `Repairs/RecipeRuns.lock`.
- Each attempt charges two calls before it starts, because the provider script can try
  a second model. The charge becomes the recorded number of calls when the run
  ends. It stays at two when that number is unknown.
- After a pass that sent a gap, the next one follows at once. When a pass finds
  no eligible gap, a newly completed reader result on the current ranking and
  selection can bring the next pass forward. The normal retry is 30 minutes.
  See [gap repair wake on reader results](GapRepairReaderWake.md).

`Store/GapRepairs.json` lists each gap with its state, reason and ticket, and the calls
charged against the budget.

`GapRepairLink.py` had two defects, which are fixed here:

- It refused its own ticket after the current dispatcher had run, because that
  dispatcher also writes `RecipeRuns.json`.
- It accepted reserved recipes whose names hold no reserved word, such as
  `parabola-focus-7`. `--reserved` now names a list of them.

## Configuration

Write a settings file with absolute paths:

```json
{
  "gap_config": "GAP_CONFIG",
  "registry_config": "REGISTRY_CONFIG",
  "repo": "CHECKOUT_WITH_THE_OWNER_REVISION",
  "worktrees": "EMPTY_WORK_FOLDER",
  "dispatcher": ["PYTHON", "-B", "REPAIR_CHECKOUT/re/automation/RepairDispatch.py"],
  "agent_command": ["PYTHON", "-I", "-B", "PROVIDER_SCRIPT"],
  "reserved": "RESERVED_RECIPES.json",
  "max_calls": 4
}
```

Then add `"gap_repairs": {"config": "SETTINGS_FILE", "sha256": "SETTINGS_SHA256"}` to
the supervisor settings and restart the supervisor. The dispatcher must come from a
revision that has the recipe limit and [usage records](https://github.com/TryUniCAD/Kit/blob/codex/repair-usage-records/Documentation/Changes/Research/Supervisor/Catalogue/Scheduling/RegistryDelivery/RepairUsageRecords.md).
Remove `gap_repairs` to turn it off.

## Verification

`CheckGapModelRepair.py` passes on Windows with the real dispatcher, a small fixture
reader and a fake provider. No model was called.

## Limitations

- On 26 December 2026, none of the 25 live reader gaps could become a ticket.
  [Pinned intake sources](PinnedIntakeRepairSources.md) lists the remaining reasons.
- A gap that already has a ticket keeps it when a changed worker gives the gap a new
  job. The old result then stays with the old job.

## Cost reporting

Use the [read-only report](GapCostReport.md) to compare usage records with the
reservation and provider log. New budget settlements include usage file digests.

## Collecting a verified proposal

The handoff recognizes the [dispatcher baseline database](../../../../Gotchas/Research/Supervisor/GapRepair/DispatcherBaselineOutput.md)
as a generated output. The Windows success and budget checks passed with the
local fake provider. Repeated wakes did not start a second call.
