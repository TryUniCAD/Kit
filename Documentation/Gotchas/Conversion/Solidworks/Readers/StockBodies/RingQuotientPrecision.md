# A small ring centre can require the unrounded quotient

The X coordinate 2⁻¹⁷ mm is exactly representable. Its decimal spelling, 0.00000762939453125, needs seventeen fractional digits. Rounding through sixteen places loses the value. Trying only neighbouring floats after rounding also skips the original quotient. Neither immediate neighbour produces the original metre word here.

For a generated ring, divide the stored word by 0.001 and try the finite quotient first. Keep it only when multiplication reproduces the exact word, including the sign of zero. Retain the [length search](../../../../../../src/convert/adapters/solidworks/Core/Preparation/Readback/ExactMm.py) for quotients that miss. The [archive cases](../../../../../../tests/Convert/Solidworks/RingRead/RingReadTests.py) reopen the small offset with and without solid reconstruction and require the JSON centre to match exactly.
