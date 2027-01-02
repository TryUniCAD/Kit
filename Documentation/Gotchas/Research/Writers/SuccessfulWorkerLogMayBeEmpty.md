# A successful worker log may be empty

An operator might expect `Worker.log` to identify a successful round-trip worker.
The worker can exit successfully without writing anything to that log, so its digest
alone does not identify the process. Inspect the parent observer's `Custody.json`
for the worker PID, observed lifetime, exit code and file digests. The separate
`oracle_identity` in `Record.json` describes SOLIDWORKS, not the Python worker.
Direct `phase` invocations do not produce parent custody.
