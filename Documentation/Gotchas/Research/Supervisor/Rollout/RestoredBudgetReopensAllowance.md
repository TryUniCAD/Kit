# A lost call budget reopens the full allowance

The repair pass reads a missing `GapRepairBudget.json` as an empty list. A restore of the configuration and exposure backups looked complete, but it did not contain this file. The next repair pass could then spend the full `max_calls` again.

Back up the work store together with the configuration. Treat a restored budget as incomplete, because calls after the backup are unknown. `GapDeployStaged.py recover` closes the remaining allowance with one unsettled reservation. Reconcile the provider records before you reopen it.
