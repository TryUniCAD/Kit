# Investigation counts in the unattended report

Run `PipelineStatus.py --config CONFIG --json` and inspect `pipeline.investigations`.
Omit `--json` for the same counts in text. Use a trusted controller store.
[Current status can reconcile the ledger](../../../../Gotchas/Research/Planning/GapStatusReconcilesLedger.md).

- `completed_investigations` counts current jobs whose results passed controller verification.
- `resolved_records` counts distinct source hashes and feature identifiers across those jobs.
  The reporter checks pinned decision reports against the job, reader revision and ranked roster.
  Class identification, unique recipe selection and matched primitive roles resolve only the corresponding investigation question.
- `original_gaps_closed` counts closures credited to those investigations. It is zero when every report explicitly leaves its gap open or sets it aside.
  This worker protocol supplies no positive original retry closure proof. Other outcomes remain unknown.

Missing record evidence leaves the total unknown. When available, `confirmed_resolved_records`
gives the deduplicated lower bound and `investigations_without_record_proof` counts incomplete reports.
Cached status and unavailable verification show unknown counts as JSON null or text `unknown`.
These counts establish no native acceptance.

## Process verification

On Windows with Python 3.14.6, run `python -B re/automation/InferenceGrid/Authoring/Independent/CheckInvestigationCounts.py NEW_DIRECTORY`.
The check used generated input and separate worker, controller and reporter processes.
One job resolved two class records and closed zero gaps. A second job repeated those records.
A third job without proof left both totals unknown. Cached output discarded injected counts.
Changing the first two evidence files withdrew both jobs from verified progress.
