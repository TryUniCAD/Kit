# A reviewed roster change creates a different intake batch

## Expectation

A retry of the same original filenames and source digests can appear to use
the same intake batch.

## Actual behavior

[`GapIntake.py`](../../../../re/automation/InferenceGrid/Authoring/Independent/GapIntake.py)
includes the reviewed-roster pin in the intake batch key. A change to this
pin creates a new batch for the same original files.

## Workaround

Save the published intake roster with each ranking. Supply both exports and
their pins to the [offline ranking comparison](../../../Changes/Research/Supervisor/Catalogue/Integration/OriginalRetryRankingComparison.md).
The comparison checks the same original filenames and digests and records
the reviewed-roster transition. The synthetic process smoke checks a valid
transition and refuses a changed pin when the batch ID is reused.
