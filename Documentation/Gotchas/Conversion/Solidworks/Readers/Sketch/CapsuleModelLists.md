# Ordinary blind bosses own three allocated model lists

The offset constructor clears the model lists at `f9d8`, `fa48` and `fa50`. Requiring those null references for a capsule caused the first typed read to refuse the ordinary part.

[Ordinary model construction](../../../../../../src/convert/adapters/solidworks/Archive/Construction/Model/InitModelMut.py) creates three distinct `suObList` nodes. Their empty rows are tuples during construction and lists after decoding. Comparing the complete decoded dictionary to a tuple-valued constructor dictionary also rejects the correct empty lists.

[Read the nodes](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Capsules/Owners/ReadCapFeatures.py) as distinct references and verify the zero count and empty rows through the typed row reader. Keep the [offset-specific handling](../../../../../../src/convert/adapters/solidworks/Archive/Construction/OffsetPlane/InitOffListsMut.py) separate. See the [capsule readback](../../../../../../re/solidworks/measurements/2026/GeneratedCapsuleSolids01.json) for the accepted archive digests.
