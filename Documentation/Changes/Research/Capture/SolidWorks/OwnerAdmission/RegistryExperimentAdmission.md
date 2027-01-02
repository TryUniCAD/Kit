# Recheck registry experiments before desktop launch

## Behavior

Registry qualification rechecks each selected experiment's full request ID and exact
cases before charge and again through the desktop oracle's guarded callback. The final
callback runs with the desktop mutex held. A missing, inaccessible, or invalid request
holds the batch before launch.

The owner releases only that batch's provisional charges. Earlier charges and receipts
remain available, and eligible requests can be selected again. `OracleAdmission.json`
records `not_admitted` for this hold. The owner does not create native rejection receipts
or consume a native void for the held batch. When the queue moves a request to `Stale`,
the withdrawn report counts its retained charges.

## Usage and limits

Use the existing [experiment settings](../RegistryExperimentIntake.md#configuration)
and [registry capture guide](../../../../../Reference/Research/SolidWorksCaptureAuthoring.md#offline-api-preflight).
The desktop admission check applies until launch. Once admitted, the batch continues
through its existing receipt settlement path.

## Verification

A private Windows Python 3.14 process smoke exercised the real oracle callback and
SQLite ledger with a stand-in for the mutex and native launch. On `b152face`, moving a
request while acquiring the mutex reached the stand-in launch. On the changed code,
withdrawal and an invalid edit both stopped it at admission. Earlier receipt bytes and
their charge remained intact, and no pending receipt or void remained for the held batch.
The unaffected request then ran once. An unchanged mixed batch ran once and settled all
its receipts. The smoke used only synthetic requests and did not invoke SOLIDWORKS.
