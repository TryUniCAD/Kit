# Windows can reuse a SOLIDWORKS process ID within a campaign

The phased 64-trial run recorded PID 28652 in both an editor and an unrelated verifier. The editor ended before Windows assigned that PID to the verifier, and the two owned process records had different startup nonces. Both workers produced their requested measurements and recorded confirmed exits.

Bind a process instance to its PID, startup nonce and lifetime. A duplicate PID can belong to a different group only when the nonces differ, both exits are confirmed, and the lifetimes are strictly disjoint. A fresh verifier still requires a PID and nonce different from the editor that saved its input. [Desktop campaign evidence](../../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Capacity.json)
