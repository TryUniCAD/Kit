# A project draft can change when a field update fails

## Expectation

A failed GraphQL request might appear to leave both the project draft and its verification field unchanged.

## Observation

One request updated the [B08 draft](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360423106) and submitted 1,067 characters for its verification field.
GitHub returned `Column value must be a valid value for text column`.
Direct readback found the new draft body and the previous 974-character field.
A shorter update succeeded with 907 characters. These observations do not establish an exact size limit.

## Workaround

Hold the [project writer lease](ProjectImportsNeedOneWriter.md) and read the draft and field by item ID.
Compare each value with the previous and proposed text before retrying.
Preserve unrelated changes. Use a short revision reference for detailed evidence.
Verify both values, status and ownership after the repair.
