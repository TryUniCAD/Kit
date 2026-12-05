# Retrying selected SOLIDWORKS desktop trials

A recovery-enabled desktop wave records the exact native attempt before launch and pins its terminal evidence after the process exits. The plan binds the original trial order, source bytes, template, stock control, checkout revision and source inventory. Each editor and verifier record binds its private request, staged byte hashes, process ID, startup nonce, confirmed lifetime, and complete worker result or failure.

Add `--record-recovery` to an original `solidworks-batch` run. If it closes with transient trial failures and healthy controls, use its terminal `BatchResult.json` SHA-256 for a selective retry.

```powershell
kit research --root $checkout encoder-round-trip solidworks-batch --source $candidate --template $partTemplate --output $newDirectory --retry-from $closedCampaign --retry-sha256 $terminalBatchSha256
```

The recovery operation reads a closed partial campaign using its explicit terminal batch SHA-256. It verifies the wave plan, attempt ledger, both stock observations, case report and published receipt hashes. A trial enters the retry plan only when every failed case has a recognized transient failure linked to a confirmed terminal attempt and every other case passed. The run leaves completed trials and their receipts in the original directory. Trials with a hard load or repair rejection are excluded.

Run the selected depths in a fresh output directory with the original source bytes, template, checkout and SOLIDWORKS build. Each selected trial reruns all four roles and earns its own receipts from fresh native controls, measurements, reopens and comparisons. A controller interruption that leaves an unconfirmed attempt requires inspection of the original evidence. The planner refuses that campaign because it cannot distinguish a pending attempt from an unreported native rejection.

An offline staged retry used the wider 24-trial campaign's original controls, receipts and a recorded transient fresh-open failure. The plan selected trials 5–8 and preserved the other 20 receipt pairs. Marking one trial with a substantive rejection excluded it while retaining the other retry candidates.

See [retained verification groups](RetainedDesktopVerificationGroups.md) for per-case outcomes and [repair-required reopens](../../../../Gotchas/Research/Workers/SolidWorks/Verification/FreshReopenRepairFlag.md) for the recorded hard-failure example.

## Fresh native retry

The installed CLI ran the four selected trials on the same desktop using the runtime-bound staged fixture. SOLIDWORKS built eight references, measured 16 original cases and freshly reopened all 16 saved edits. Trials 5–8 passed both writer receipts. The 20 previously passing receipt pairs and their attachments still matched their sealed hashes. Those 20 trials are excluded from fresh throughput. [Retry evidence](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/TargetedRetry.json) · [Checkout byte requirements](../../../../Gotchas/Research/Workers/SolidWorks/Verification/DesktopRecoveryCheckoutLineEndings.md)
