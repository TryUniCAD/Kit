# Pattern relations name their pattern, not their spacing

SOLIDWORKS reports one relation of type 57 for every copied entity of a sketch pattern. The saved relation holds two arc handles, an index into the pattern table of the sketch, and a multiplier. It has no distance and no subtype.

The pattern table holds the counts, the unit direction and the step. The copy lies at multiplier × step × direction from the seed. This holds for one direction only. The table has a second count, but no second step or direction with a proven meaning, so the reader refuses a pattern that uses it. Linear and circular patterns use different tables, but the relation type is 57 for both, so the number alone does not show the subtype.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedLearnedValues.md) for the evidence and limits.
