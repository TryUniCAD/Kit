# A passing edit case can prove a refusal

A passing `TestEditedJson` result might appear to demonstrate that the CLI published the edited part. In the [Windows run for PR #940](https://github.com/TryUniCAD/Kit/actions/runs/52349673521) the two call records have no captured branch information. The [source check](https://github.com/TryUniCAD/Kit/blob/d8feb8edf3b923258895c010bc3280dd974adf25/tests/Convert/Solidworks/PlainWriting/MakeEditSource.py) can correctly verify a refusal on an incompatible compressor and return before the edit. Duration and interpreter version alone cannot establish publication.

Read the [per-profile record](../../../Changes/Commands/Parts/SolidworksMeasuredEditProof.md) in the captured stdout section of the platform report. Require `cli_restored`, both measured digests and a passing call for each Windows profile before reporting a successful edit and restoration. Keep stream-only results and refusals separate.
