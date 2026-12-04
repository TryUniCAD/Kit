# Bind scale factors after native feature creation

The campaign's uniform-scale research recipe now creates its input from the current numeric user-parameter value. After creating the feature, it binds the feature's model-parameter expression to `scale_factor`. This preserves the editable named dependency instead of passing the named expression into `ScaleFeatures.createInput`.

A controlled native contrast on Fusion build `2706.1.17` found that a numeric string input and a real input both create a valid feature and accept the later named binding. Passing `scale_factor` directly as the input string fails at `ScaleFeatures.add` with `invalid expression`, despite the user parameter already existing. The recipe uses the numeric-real route explicitly; it has no fallback.

The existing verifier still requires a uniform feature at the origin, the exact `scale_factor` dependency, and independent body count, volume, center and bounds. The diagnostic's real-input case passed a factor of 1.5 with volume 27,000 cubic millimetres, an edit to 1.65 with volume 35,937, restoration, and saved baseline reopen. Healthy controls bracketed all three contrast cases. This is diagnostic evidence; a new committed canonical capture and fresh-process phase B remain required before native qualification. Complete decoding and production acceptance remain unclaimed.

Evidence: job `082e4b3ce3df1aa1fe6cd791e36b7ca8`, source `44b4e49cb2286c83aca7c4df26aea728eaa3df74`, report SHA-256 `d728d60f57fe537ab5c834f2b3cbea9de360e4b8d4faaf68401a43de07e86d96`.

See [the named-input gotcha](../../../Gotchas/Research/Workers/Verification/Fusion/FusionScaleNamedInputExpression.md) and [Autodesk's scale sample](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/scaleFeatures_add_Sample.htm).
