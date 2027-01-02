# The exact millimetre quotient can fall between all search candidates

A circle centred at 2⁻¹⁷ mm along X stores a finite metre coordinate. Dividing the native coordinate by 0.001 recovers exactly 0.00000762939453125 mm. Rounding through sixteen fractional digits loses the last digit. Searching only the adjacent binary values after rounding skips the one value that reproduces the original word.

Keep the existing preference for short decimal inputs. Try the unrounded quotient before moving to adjacent floats. Every candidate must still satisfy the original exact comparison. The [small offset input](../../../../../tests/Convert/Solidworks/PartConversion/ConicSolids/MakeSolidInput.py) goes through archive generation and the default strict read. The [reader](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/Conics/ProveConic.py) checks all regenerated streams in order before returning the derived body.
