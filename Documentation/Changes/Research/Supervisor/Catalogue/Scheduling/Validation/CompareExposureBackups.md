# Compare two retained validation inventories

Run from the independent tools directory with two standalone backup files
and separately retained file digests. First [inspect each backup](InspectExposureBackup.md)
against its own frozen baseline and inventory.

```sh
python -IB CompareExposureBackups.py --a FIRST --a-sha256 FIRST_PIN --b SECOND --b-sha256 SECOND_PIN
```

The report counts rows present in A and missing or changed in B. Swap the
inputs to check the opposite direction. Exposure ownership changes, missing
training or validation rows, frozen payload changes and projection state
transitions have separate counts. Only reserved projection slots contribute
to pending and completed marker counts. Ordinary refusal reasons can use the
same words. The output omits individual identifiers.

The command streams verified copies into private temporary storage and
compares ordered rows. Allow room for both images. Keep the originals and
temporary directory under owner control. Companion files or a detected
source change cause refusal. The shared timeout defaults to 30 seconds,
accepts values above zero through 60 and cannot bound operating system stalls.

Exit zero means the comparison ran, including when it found differences.
Neither direction establishes chronology, freshness or recovery eligibility.
A return to pending can also reflect an interrupted replay. Reconcile
differences with the independent owner history before resuming validation.

## Verification

Run `python -IB CheckExposureComparison.py`. Synthetic WAL-mode snapshots
covered both directions, missing and changed rows, both projection state
transitions, an ordinary refusal named complete, pin mismatch, a companion
file and identifier suppression. The separate inspector smoke also rejected
a source change during inspection. No live evidence was used.
