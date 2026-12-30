# An older call budget looks complete

A budget file from an earlier backup is valid JSON and contains every charge of that backup. A comparison with the same backup cannot show that later charges are gone. The repair pass then spends these calls again.

`GapRepairs.json` records the charged total of the last repair pass. Compare the budget with that total. Read and copy the report before the budget, because the repair pass writes its charges to the budget first. A reconciliation lowers the budget, so the owner must also correct the total in the report.
