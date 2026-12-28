# Preview training ownership before a freeze

Use `--preview-training` with the [inventory-linked freeze](InventoryLinkedFreeze.md) to check which existing claims a proposed training inventory would supersede. The preview runs the same training discovery, including archive reads when the inventory requires them. It requires the same authorization for the inputs. Use an exclusively controlled, standalone store copy and the five independently retained custody inputs. Keep the report outside the store, custody directories, report roots and source checkouts.

```powershell
python -B IndependentRules.py $Store --output $Preview freeze $Selection --preview-training --training-inventory $Inventory --training-inventory-sha256 $InventoryPin --training-baseline $PriorBaseline --training-baseline-sha256 $BaselinePin --training-store-sha256 $StorePin
```

The command checks prior history, collects the proposed training inputs, then reopens a verified, read-only snapshot for the comparison. A completed preview writes a new aggregate report, returns exit 3 with status `held`, and leaves `baseline` null and `freeze_committed` false. It never opens the writable exposure store. Failure to verify an input withholds the report.

Each count refers to distinct worker and token pairs. The same token used by two workers contributes twice.

| Field | Meaning |
| --- | --- |
| `existing` | Training identities retained for the participating workers |
| `added` | Newly proposed identities with no current owner |
| `displaced` | Proposed identities currently owned by someone other than training |
| `training_growth` | Sum of added and displaced identities |

Investigate displaced claims before a real freeze. The preview cannot identify how many qualifications would be affected. A zero count grants no authority, proves no case unseen and cannot establish completeness of the inventory. Default freezing still [gives training precedence](../../../../../../Gotchas/Research/Automation/TrainingSupersedesReservations.md). Use a fresh report destination and recheck all inputs for any subsequent freeze. Changes to gate code require a new baseline before validation.

## Verification

A Windows Python 3.14 process exercise used synthetic shell controls, a synthetic registry and a restricted SDK fixture. The preview reported three existing pairs, five additions and one displaced claim. A normal freeze on a separate synthetic copy produced exactly those changes. Repeating the preview yielded the same report. An occupied report path, store output, receipt output, stop marker destination, missing evidence and three changed digests were refused. The preview preserved the database bytes and created no database companions.

A separate synthetic supplemental archive exercise with the SDK reported five existing pairs, three additions and zero displaced claims. The subsequent ordinary freeze produced eight training pairs. No native capture, unseen validation or original retry ran in either exercise.
