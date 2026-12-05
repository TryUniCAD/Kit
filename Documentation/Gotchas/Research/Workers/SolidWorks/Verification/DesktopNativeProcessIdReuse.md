# Windows can reuse a SOLIDWORKS process ID within a campaign

The phased 64-trial run recorded PID 28652 in both an editor and an unrelated verifier. The editor ended at Unix time 1796391824.28. Windows assigned the PID to the verifier 392.98 seconds later. The owned process records had different startup nonces and confirmed exits.

Bind a process instance to its PID, startup nonce and lifetime. A duplicate PID can belong to a different group only when the nonces differ, both exits are confirmed, and the lifetimes are strictly disjoint. A fresh verifier requires a PID and nonce different from the editor that saved its input. Stock controls reserve distinct PIDs. [Desktop campaign evidence](../../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Capacity.json)
