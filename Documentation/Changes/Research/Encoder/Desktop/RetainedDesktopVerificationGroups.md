# Retaining independent SOLIDWORKS verification groups

The desktop encoder records a failed native editor or reopen group against the affected cases and continues independent groups. An editor group must publish all its observations and confirm its process exit before its saved inputs are eligible for fresh reopen. A verifier group must also publish all its observations and confirm its exit. A native load error that requests repair is a terminal rejection for the group. Existing transient failures use the configured attempt limit.

The verification report contains one verdict for each requested case. A desktop trial earns both writer receipts only after all four original cases, their saved-edit reopens, the independent geometry checks and the writer replay succeed. Both stock measurements must pass under the same application build, with the candidate sessions between them. A control failure, source drift or ownership mismatch invalidates the batch.

The campaign keeps the per-group requests, worker results, failures, and confirmed lifetimes in its output directory. Review partial results under the original batch report. Supply a new output directory to start another campaign.

Two retained 64-trial failures exercised the exact input and flag checks. Their staged files matched the recorded SHA-256 hashes and both retained load error 2,097,152. The original timing remains a failed campaign. [Fresh-reopen repair flag](../../../../Gotchas/Research/Workers/SolidWorks/Verification/FreshReopenRepairFlag.md)

A separate retained-evidence audit verified 48 of the 64 trials. Each passing trial had all four original measurements, fresh reopen and independent geometry checks, and both exact writer receipts. The other 16 lacked the required fresh reopens. A scoped rejection preserved an independent passing case. Changed input bytes, a mismatched process nonce, and an invalid trailing control each invalidated the entire verification batch. [Retained campaign audit](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Retained64.json)
