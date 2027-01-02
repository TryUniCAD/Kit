# Distinct metre seams can coincide in millimetres

The [native seam check](TranslatedCircleSeams.md) orders both circles after translation in metres. The same additions can give equal coordinates in the original millimetre sketch.

At X = 2 mm, radii of 3 mm and the next larger binary64 value, 3.0000000000000004 mm, both put the seam at 5 mm. Scaling the centre and radii separately by 0.001 before addition gives 0.005 m and 0.005000000000000001 m. The second addition rounds in the opposite direction.

Translation along Y can also collapse a bound without moving either X seam. At Y = 2⁵⁷ mm, adding 9 mm leaves Y unchanged while subtracting 9 mm moves the coordinate down by 16 mm. A negative centre reverses which bound collapses. At Y = 2⁶⁰ mm both collapse.

Check the original millimetre values in [ring preparation](../../../../../src/convert/adapters/solidworks/Core/Preparation/Ring/PlanRing.py) as well as the converted metre values. Require distinct positive X seams and finite outer bounds on both sides of the centre along Y. The [archive integration cases](../../../../../tests/Convert/Solidworks/RingBoss/RingRejectTests.py) cover each rounding boundary.
