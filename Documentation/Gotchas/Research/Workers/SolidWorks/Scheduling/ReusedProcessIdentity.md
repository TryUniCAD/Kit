# Windows reuses process identifiers

Expected: a newly launched verifier always has a different PID from its editor.
Actual: Windows can assign the exited editor's PID to a later verifier. Numeric
inequality therefore rejects a valid separate process.

Use the retained nonce, exact attachment and confirmed nonoverlapping process
lifetimes. Reject nonce reuse, overlapping ownership or missing exit evidence.
The partial desktop ledger, recovery controls and verification batch follow this
rule. See [process identifiers](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers).
