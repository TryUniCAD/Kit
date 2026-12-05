# Programme runs nest reader evidence below Catalogue

Expected: an installed CLI catalogue probe can find its result, resident reader report, and controller ledger after the command exits.

Actual: the continuous SOLIDWORKS route writes those artifacts below `Run/Catalogue`.
The older probe read `Run/CatalogueResult.json` and failed after accepting the programme's exit code.
The [failed shard](https://github.com/TryUniCAD/Kit/actions/runs/47550809577/job/145770190434) reported the missing file without the captured child output.

Check the programme result and final sealed snapshot before reading the nested catalogue artifacts.
Keep controller, reader lifetime, memory, and document comparison requirements unchanged.
See the [acceptance change](../../../../../Changes/Research/Encoder/Desktop/CatalogueReaderProgrammeEvidence.md).

The latest reader summary also belongs only to the final child invocation.
A programme's final no-progress child can own an idle reader after an earlier child completed every rescan.
Compare ledger identities to the immutable `ReaderSessions/*/Stopped.json` evidence, validate every lifetime, and require exactly one active reader to account for every rescan.
Do not treat the latest idle PID as the owner of retained earlier results.
The [later candidate](https://github.com/TryUniCAD/Kit/actions/runs/47557447575/job/145791261793) exposed this separate lifetime mismatch.
