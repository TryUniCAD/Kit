# Owned automation registration can time out while the native process is alive

## Expectation

Native startup recovery should handle an owned instance that never exposes its automation interface, after confirming that instance's exit.

## Observed behavior

The parent-owned CD6 run at combined revision `4ecc0e8a9ffeb1f521067452dd84a8db5df15d84` recorded `Owned SOLIDWORKS automation unavailable global_rot=0 owned_rot=587 rejected_calls=0 process_exited=False` for one author phase. Windows PowerShell wrapped the recorded diagnostic between `automation` and `unavailable`, with CRCRLF separators. The worker exited with code 1 before attachment, while the native process was still alive. The launcher then confirmed its owned cleanup. This was neither a native crash, an outer phase deadline nor an RPC error, so the initial group recovery classifier rejected it without an internal retry. An independently recovered RPC group does not prove complete campaign acceptance.

## Workaround

Use the [bounded registration retry](../../../../../Changes/Research/Supervisor/Catalogue/CatalogueGroupRecovery.md). Normalize diagnostic whitespace before matching the exact owned-registration text and counters, only before successful attachment, with a nonzero worker exit and separately confirmed owned native exit. Preserve the failed session and record the retry kind. Keep the three-attempt phase limit. Other validation failures and unknown process exits do not become retryable. Source `6981e73ec2060905b4ee0ec480a4dc477ece97a4` classified the preserved CD6 lifetime and wrapped log correctly; its wrapped-diagnostic process regression passed in 1.34 seconds. This is classification evidence, not revised native campaign acceptance.
