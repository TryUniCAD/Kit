# Recover a checked catalogue return

Use the existing [independent cohort supervisor](../IndependentCohort.md) with the same pinned configuration and output directory in resume mode. Keep the owner lock, launch allowance, selection and stop checks in force.

| Saved entry | Owner action |
| --- | --- |
| prepared | Recheck the sealed plan and host before attempting admission. |
| admitted | Stop for owner review. An output file alone does not establish a checked return. |
| incomplete | Recheck the committed evidence and promote a matching checkpoint without relaunching the worker. |
| returned | Recheck the evidence and skip this capture. |
| held | Preserve the ledger and logs for owner review. |

Admission records the pre-existing result digest or absence and requires zero completed jobs. Return requires progress, a changed result digest, the plan digest, exact sample roster and boolean verification flags. The result status must agree with the worker exit. Completed and paused use exit 0, failed uses 1 and coverage incomplete uses 2. A returned entry preserves partial results even when some cases failed. It does not automatically retry unfinished jobs. Independent verification determines which evidence qualifies.

Keep the committed snapshot, catalogue result, sealed inputs, ledger and logs together. Older entries without the admission evidence require owner review. Never promote a partial file or reconstruct a missing digest from a later result. See [stale catalogue output](../../../../../../Gotchas/Research/Automation/StaleCohortReturn.md).

## Verification

A Windows Python 3.14 exercise ran 38 synthetic scenarios using separate processes, SQLite locks and file replacement. It rejected stale queued results, invalid statuses, mismatched rosters and malformed verification flags. Interruption after committing a complete checkpoint recovered with one launch per synthetic cohort. Earlier interruption required owner review. The exercise covered process termination only. Native acceptance, unseen validation and original retries remain open.

After final snapshot publication, follow [sealed cohort recovery](SealedCohortResume.md).
