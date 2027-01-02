# A ring's loop order reverses its driver order

The first recovered loop might appear to belong to the first sketch parameter. The [generated ring reader](../../../../../Changes/Solidworks/Inspection/Parts/Curves/GeneratedRingSolids.md) returns the inner loop first, but the parameter list starts with the outside radius. Pairing the lists by position can exchange the bore and the wall.

Use the radius relation's `parameter_id` and the referenced entity ID. Apply both edits before validating the final radii. For example, a 4 mm bore radius and a 9 mm outside radius can change together to 13 mm and 16.25 mm. Applying the bore change alone would collapse the wall.

See the [ring edit evidence](../../../../../Changes/Commands/Parts/SolidworksRingEdits.md#evidence) for independent bore, wall and combined changes.
