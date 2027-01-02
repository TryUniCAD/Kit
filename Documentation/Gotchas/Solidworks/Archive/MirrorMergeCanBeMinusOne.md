# A merged mirror can save minus one

`moMirrorSolid_c` +0x9c0 is the merge choice of a body mirror. A save made through the API holds -1 for on. The loader only compares it with zero.

Do not require 1, and do not publish the raw number.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureChoices.md) for the evidence and limits.
