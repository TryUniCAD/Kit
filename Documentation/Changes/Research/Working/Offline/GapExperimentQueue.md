# Queue experiments for gaps that wait for evidence

`ExperimentQueue.py` designs new controlled saves for a gap that a decision report
could not settle, queues them for the capture registry, and gives the verified
results back to the same gap. It starts no capture and calls no model.

## What already existed

| Module | Covers | Missing before this change |
| --- | --- | --- |
| `GapExperiments.py`, `RefillCandidates.py` | Match a gap to a recipe and plan a probe with a holdout | Nothing consumed the plans |
| `DecisionWorker.py` | Names the open fields and the missing controls of each recipe | The request stayed inside its report |
| `GapProgress.py`, `GapIntake.py`, `SuperviseResearch.py` | Ranking, one attempt for each gap state, ledger and wakes | No way to give captures to one gap |
| `RegistryQualification.py` | Admission, charges, capture and receipts | Accepted only its own recipe plans |
| `BlindCaptureRequests.py`, `DirectionCaptureRequests.py` | Requests for P03 pairs and for boss directions | Not driven by gaps |

## Behavior

- After each wake, every `design_decision` gap in `waiting_evidence` gets one request
  or one refusal in `Queue.json`. The refusal names the missing capability.
- The design covers every recipe that lacks a control. It uses the default case
  for training only if unexposed. It chooses fresh training and reserved cases
  from the domain under [the exposure rules](Experiments/ExperimentExposure.md). Each case
  has two baseline saves, edits of one input, and an inch save as negative control.
  Recipes that test the most open fields for each save come first.
- The registry's own checkout compiles the cases, so the request holds exactly what
  would be captured.
- A request is named by its content: gap state, decision report, reader, rules,
  capture tools, designer and reserved list. A change in any of them moves the old
  request to `Stale`. The same state gives the same bytes.
- Returned files must match the case, tools, hashes, file names and application build
  of the request. Only then does the gap get a new job identity with the training
  saves. One gap state gets one experiment, so a gap that stays open is not captured
  again and again.
- The job identity names the returned roster once. The worker pin covers the configured
  rosters only, so an answer for one gap does not repeat the others. The field `returned`
  covers the hash of the returned roster and what the worker's gate gives for each of its
  saves. The queue passes that value in `GAP_RETURNED_PIN`, and the worker works it out
  again before it decides and before it publishes. A returned save that changed ends the
  run. If it changed after the gap was answered, only that gap is new work.
- Returned saves lapse when their recipe is reserved later or the capture tools
  change. The gap goes back to its earlier state, and no worker reads them.
- A later change of the designer or of an unrelated reservation does not withdraw
  returned saves. They are verified native files, and the worker judges them again
  with the current rules. A change of the gap state itself does ask for a new request.
- The queue hashes the receipt of a reserved case but never reads it. Reserved saves
  are never listed for a worker.
- A withdrawn request keeps its full budget until the registry reports how many of its
  cases were charged. Its captures can still be running before that.
- `DecisionWorker.py` takes the owner of an edit from the program recorded with that
  save. The catalogue decides only for a save that recorded no program. Before, a save
  of a newer recipe was not counted as an edit.

## Configuration

Supply a [complete exposure history](../GapExposureHistory.md) when ranking.
Missing, held or preview-only history blocks new requests. A selection made
before history was recorded needs a fresh ranking.

Add `experiments` to the gap configuration. Without it, or with `enabled` false,
nothing changes. `capture_budget` counts cases, not files, over the life of the queue.

```json
"experiments": {
  "enabled": true,
  "queue": "C:/path/to/ExperimentQueue",
  "capture_budget": 4,
  "reserved": "C:/path/to/Reserved.json",
  "registry": {"root": "D:/path/to/checkout", "revision": "FULL_COMMIT", "output": "D:/path/to/registry/output"}
}
```

The registry must run a revision that reads the queue and must have its own
`experiments` setting. A request never authorizes a capture.

## Verification

`CheckExperimentQueue.py` runs the real queue and the real registry intake in
temporary folders on Windows, with a stand-in for the native batch. It covers
disabled, over budget, refused, killed twice, repeated, held files, stale, and 12
kinds of bad result, plus a reservation made after the capture and after the return.

A dry run on a copy of the live gaps gave one request for three waiting gaps. A
replay with retained registry saves of `curve-helix` and `curve-spiral` went through
the real decision worker. Both class explanations were contradicted, and the
remaining integer needs a third recipe. No SOLIDWORKS process was started.

## Limitations

- [Primitive and control requests](Experiments/OutstandingExperiments.md) also
  enter the queue. An unknown builder stays held until the registry can compile it.
- A recipe without a parameter domain is refused, because no independent case can be
  reserved.
- Nothing evaluates the reserved cases yet.
- The default registry exits on drain. [Owner follow mode](https://github.com/TryUniCAD/Kit/pull/1065)
  handles subsequent requests and withdrawals when enabled on the registry checkout.

See [training return custody](Experiments/TrainingReturnCustody.md) for reuse after publication.
