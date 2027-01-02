# Two occurrence path layouts can reproduce the same bytes

## Expectation

Substituting the current field layout in an older mirror should change the reconstructed Design stream or fail to decode.

## Observation

The [controlled substitution](../../../../../../re/Fusion/ActMirror/Schemas.py) retained the saved version number while changing one class layout at a time.
Version 4 of `BaseOccurrencePathValue` stores `instanceIndices`.
Version 5 stores `passiveOccurrencePath` with a nested `instanceIds` sequence.
Both layouts reproduced the [same bytes in 19 files](../../../../../../re/Fusion/ActMirror/Evidence/Report.json), including eight nonempty paths.
The current layout needed its nested value class in the profile.
Omitting that dependency causes a declaration error before any bytes are compared.

## Workaround

Select the exact version from the segment metadata.
Check the recorded field names and types, including inherited groups and nested values.
A class can have no primary object IDs and still supply fields.
Compare the path with an independently saved assembly before inferring migration behavior.
Keep the [strict mirror check](../../../../../../src/convert/adapters/Fusion/Native/Mirrors/CheckMirrTypes.py) in place.
