# First-phase cleanup can replace the primary exception

## Expected behavior

A failed baseline measurement or save remains the reported phase failure.
A second failure during cleanup is recorded separately.

## Observed behavior

`ProgramFirst` formerly called `Close` from an unguarded `finally` block.
In desktop-retention mode, closing an unsaved document rejects its missing saved identity.
That cleanup exception replaced the original failure.
The original pilot retained no primary stack for this attempt.

The diagnostic composition preserved `IMassProperty2.set_SelectedItems`, HRESULT `0x80010105`, and recorded the saved-identity cleanup error separately.
All three diagnostic attempts failed honestly and all three owned exits were observed.
This established a reporting defect, not successful native geometry or API repair.

## Repair and limits

Catch the original exception, call `CloseAfterFailure`, and rethrow with `throw;`.
Call ordinary `Close` after the successful path.
Keep cleanup failures after successful work visible.

The helper stores secondary failures in `Exception.Data` and writes them to standard error.
The older public timing schema does not serialize that field.
Other cleanup sites and the underlying native API fault remain separate work.

See the [change and evidence links](../../../Changes/Research/Workers/FirstPhase/FirstPhasePrimaryFailures.md).
