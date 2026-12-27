# Inspect the recorded verdict when resuming a sealed cohort

For unattended use, see [current supervisor qualification](CurrentCachedQualification.md).

Use the existing supervisor resume mode with the original configuration and output directory. The owner takes its normal lock. When the snapshot status is `returned` or `held`, it skips host initialization, selection, native capture and verifier launch. It checks the saved plans, catalogue returns, snapshot, verifier completion log and exact report seal in the configured exposure database. The database is opened read-only.

A verified historical result reports `status=historical_verdict`, the recorded status and lists of previously qualified and held slots. Exit 0 means the saved verdict qualified every reported slot. Exit 3 preserves a prior hold. Both leave current eligibility and native acceptance unestablished. A downstream consumer must independently recheck current ownership and qualification.

An interrupted verifier can leave a log without a final report. A final snapshot without a complete verifier record also requires owner review. Preserve all artifacts. Do not remove the log or replay the selector to obtain a new verdict. See [selection after exposure](../../../../../../Gotchas/Research/Automation/SelectionAfterVerification.md).

## Verification

A Windows synthetic process exercise covered completed and held verdicts, a previous cohort, interrupted publication and verification, changed evidence and missing report seals. The historical inspection preserved the existing files and did not launch the synthetic selector, native worker or verifier again. No SOLIDWORKS process ran.

A held capture must end at the first held cohort, after any returned cohorts in launch order. Resume checks its sealed report without launching the remaining batches. It always reports a hold and requires owner review. The revised 49-scenario exercise included no progress and missing results in two-batch plans. Neither inspection launched a second worker.
