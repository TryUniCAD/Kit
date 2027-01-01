# Capsule keyword lengths follow document units

A keyword value that looks like a millimetre length can come from a metre document. On the first Top capsule the ordinary keyword projection reported `0.017311 mm`. The forward blind parameter holds `0.017311 m`, so the correct public length is `17.311 mm`. The same geometry authored in millimetres had the correct number under the earlier interpretation.

Use the document length code in `f9b8` to recreate the display units. The analysis table in `f9c0` uses metres in both variants. Bind the typed D1 and operation from the same [depth owner](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/ReadDepthOwner.py) before projecting parameters or the feature timeline. The [paired readings](../../../../../../re/solidworks/measurements/2026/GeneratedCapsuleSolids01.json) show the same public depth across units.
