# A measured JSON model has two part locators

A caller might expect the original locator in the JSON to select the destination for a depth edit.
That locator identifies the baseline. Kit needs it to regenerate the source without opening the original file.
The edited file can have a different name, save time and measurement.
Reusing the baseline locator for that file can change its digest.

For a binary stream, supply the measured output locator in `write_values["final_destination"]`.
Keep the source locator in the JSON unchanged. A staged path uses the actual final path.
See the [SDK procedure](../../../Changes/Solidworks/Construction/MeasuredPartSdk.md) and
[edit and restoration cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdSdkEditTests.py).
