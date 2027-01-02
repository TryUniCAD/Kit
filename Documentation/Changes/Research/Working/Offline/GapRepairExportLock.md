# Stage gap repair exports outside the ledger write transaction

`GapRepairLink.py export` keeps the per-job lock from admission through
publication. It releases the ledger write transaction before compiling replay
cases, copying the allowed archives, and waiting at the optional test
checkpoint. Other processes can update the ledger during this interval.

Before publication, export opens a fresh write transaction and checks the current
ranking, job and replay status, investigation, reader and owner pins, owner hold,
reservations, and publication paths. It matches the current plan and receipts
against the evidence from the successful compilation. It verifies the original
sources and registry archive hashes again. A failed check discards the stage.
The verification still reads evidence while holding the write transaction.

Use the existing [export command](GapRepairTicketLink.md). On Windows, the
synthetic process smoke passed with Python 3.14 and the pinned Windows process
dependency:

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/CheckGapRepairLink.py --synthetic-export
```

The smoke completed a ledger status update while export was paused, rejected
a concurrent export of the same job, and verified publication and repeat
behavior. It also checked seven late refusals for changed configuration,
the gap stop marker, completed replay, changed receipt, changed archive,
an owner hold, and changed reservations. The inputs were synthetic.
