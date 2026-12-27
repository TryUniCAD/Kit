# Check a writer dispatch journal during measurement preflight

Pass `--journal` and `--journal-sha256` to `CheckWriterAttestationPrerequisites.py` alongside the packing file, its digest, the ordered predecessor paths and the two independent decision hashes. Follow the [dispatch replay procedure](VerifyWriterDispatchJournal.md) for directory layout and custody.

The checker replays the journal and compares both endpoints with the decision history used for the retained builds. The report includes the result under `offline_checks.dispatch_journal`. Supplying only one journal argument, omitting decision hashes or providing inconsistent evidence stops the check before reporting.

A legacy diagnostic without the pair reports `not_supplied` and adds the `dispatch_journal_missing` hold. The remaining requirements for native evidence, six-phase measurement and owner review still apply. The report never authorizes capture or publishes a measurement receipt.

## Verification

A Windows Python 3.14 process exercise used synthetic marker bytes. Three diagnostic paths stayed held, including a replay with six observations and 278 numeric checks. Fourteen invalid inputs produced no preflight report, including an altered start, a mismatched endpoint, changed worker custody and a changed build manifest. No native application ran.

To check the dispatch allowance records in the same run, add the [owner ledger arguments](WriterAccountingPreflight.md).
