# A notch centre can lie inside the selected stock

A one-side notch may look like a minor arc cut by a tool outside the block. The [stock check](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/StockBodies/HasOneRemnant.py) also admits a centre on the edge or inside it if the cutter clears all other edges. Using an unsigned distance gives the smaller removed segment for both centres.

Keep the outward offset signed. The angle of the removed arc is twice the arccosine of the offset divided by the radius. Reflecting the centre across the same edge preserves the chord but changes the angle and the moment of the removed area.

The [major notch input](../../../../../tests/Convert/Solidworks/PartConversion/CutSolids/MakeCutInput.py) puts the centre at x = 4 mm and the left edge at x = 3.5 mm with a radius of 5.625 mm. The [independent section calculation](../../../../../tests/Convert/Solidworks/PartConversion/CutSolids/CheckCutMass.py) checks the area, volume and centroid. This case has no native measurement.
