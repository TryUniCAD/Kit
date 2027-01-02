# Run the owner-controlled native writer observer

AUTO-09 belongs to Codex on #935. On the licensed owner host use a trusted
checkout with the SDK installed and a separately retained policy digest.

~~~powershell
python -IB re/tooling/sw2026/RunLiveWriter.py --permit PERMIT_PATH --permit-sha256 OWNER_PIN
~~~

The JSON permit requires schema kit.writer.live.v1, approved set to true,
expires_unix in integer seconds and roles in this exact order. ControlBefore,
EditControl, CandidateGenerated, ControlAfter, CandidateReopen, FinalControl.
Supply absolute local paths for phase_inputs (directory), ledger (existing
shared admission database), output (new directory), retained (new file
outside output) and stop (absent marker). Pin PhaseInputs.json with
phase_sha256 and the initial ledger with ledger_sha256. Place the retention
file in owner-controlled storage. Remove the permit or create the stop marker
to block further launches. An in-flight worker retains its own timeout.

The exclusive ledger lock spans all six charges and retention. After a crash
reconcile charges and check process ownership before clearing a stale lock.
The final control repeats the closing request in a fresh process after reopen.
The retained record binds the terminal journal and reconciled ledger.

Source review traced each admission into the existing native worker and
reviewed the process lifetime and journal checks. No live run was authorized
or performed. A finished sequence still requires independent owner review.
