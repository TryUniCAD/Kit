# Freeze rules against a custodian inventory

Use a private, standalone copy of the owner's evidence store with exclusive access. Complete the [location precheck](TrainingScopePrecheck.md) first. Obtain the inventory digest, prior baseline JSON and digest, and logical store digest from the independently retained checkpoint. The inventory includes the exact file digest of Exposure.sqlite3. Do not generate replacement pins from an unverified restore.

From the independent authoring directory run the following command with absolute paths and an unused report destination.

```powershell
python -B IndependentRules.py $Store --output $Report freeze $Selection --training-inventory $Inventory --training-inventory-sha256 $InventoryPin --training-baseline $PriorBaseline --training-baseline-sha256 $BaselinePin --training-store-sha256 $StorePin
```

To inspect the effect on prior reservations first, append [`--preview-training`](PreviewTraining.md) and choose a report path outside the inventoried directories. A preview never publishes a baseline.

Supply all five options together. Without them the existing freeze interface remains available. The linked route checks schema, integrity, prior worker coverage and training ownership before opening the store for writes. Each training file must be listed and match its digest. Include receipts, reports, referenced archives, checkpoints and enabled controller objects. A replayable catalogue requires replay permission. Use a standalone controller ledger without companion files.

The baseline records file digests, directories, expected absences and exact receipt, report and checkpoint rosters. Verification and refill recheck this evidence. The writable exposure database has its own history checks and is excluded from immutable input pins. [File digests alone miss new entries](../../../../../../Gotchas/Research/Automation/FrozenRosterAdditions.md).

A successful freeze publishes a held report and exits 3. Preserve the store and report. Independently measured disjoint cases are still required. Stop on a custody error and reconcile with the owner. This command cannot establish that the owner supplied every historical exposure or detect a coordinated rollback of all external evidence.

## Exercise

A Windows Python 3.14 synthetic process run passed 17 checks. The CLI preserved prior exposure and refusal rows, rejected three incorrect pins and three extra input files, and published one held baseline. The frozen checker rejected seven changes and accepted the restored inputs. The fixture used a plan-only cohort and synthetic evidence. Native acceptance and original-part retries remain unverified.
