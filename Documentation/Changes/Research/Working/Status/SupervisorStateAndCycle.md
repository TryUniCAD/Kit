# Supervisor state in reports and one full gap cycle

The status command can now say whether the supervisor is running, and one check
follows a gap through the whole pipeline under one supervisor.

## Behavior

- `SuperviseResearch.py` records its own process creation identity when
  `gap_progress` is configured. The repair pass records the identity of its child.
- `PipelineStatus.py --supervisor` reports `running`, `not running`, `stopped`, or
  `unknown` with the reason. It also gives the seconds since the last update. A live
  process that has not published for 180 seconds is unknown, not running.
- The first repair pass waits until the intake has ranked a batch. Before, it could
  start earlier, fail with `intake has no ranked batch yet` and be held for 30
  minutes on a fresh start.
- Reports from an older supervisor still read
  `unknown (supervisor identity not recorded)`.

## Verification

`CheckPipelineCycle.py` runs one real supervisor over three repository parts:

1. The real reader and ranking produce the gaps. Retained controls and the frozen
   rule run on them.
2. An experiment request is published once. The repair dispatcher spends its two
   permitted calls on a local fake provider and then holds.
3. The supervisor is killed. The report says `not running`.
4. A registry capture arrives while it is down. The restarted supervisor finishes
   the waiting gap once and repeats nothing.
5. The stop marker ends the run. The report says `stopped`.

Each report is compared with the ledger. The design decision, the reader cause, the
SOLIDWORKS capture batch and the model provider are stand-ins. The polling interval
is shortened.

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/CheckPipelineCycle.py \
  --reader-root READER --reader-revision COMMIT \
  --registry-root REGISTRY --registry-revision COMMIT \
  --dispatcher REPAIR_DISPATCH --replay-argv REPLAY_JSON --output NEW_DIRECTORY
```

On Windows it passed five of five at `e47632c17f`, with four reports. The first
version of the check found the 30 minute repair hold. At the same revision
`CheckUnattended.py` passed ten of ten, `CheckGapSupervision.py` passed, and
`CheckGapModelRepair.py` passed `success`, `supervised` and `intake`.

`CheckUnattended.py` expected the rule reason used before
[original replay coverage](../Rules/RuleReplayOriginalCoverage.md). It now expects
the current one.

## Restart and intake checks

The reporter withholds the next action when the intake folder changes, a
replacement batch appears during verification, or intake fails. Cached reports
can still show historical progress. Missing process identity leaves the worker
state unknown. The cycle check verifies process identity before signalling and
checks that restart preserves attempted jobs and reconciled charges.

The revised Windows cycle passed six checks with four reports. All 14 attempted
jobs survived restart. Only the returned request retried, and the two simulated
calls stayed reconciled. A separate offline replay of a completed investigation
showed no actionable work from its cached report.

## Limitations

- No SOLIDWORKS process, paid model call or unseen part is used. Native acceptance
  and blind validation are not established.
- A supervisor started before this change must be restarted to record its identity.
