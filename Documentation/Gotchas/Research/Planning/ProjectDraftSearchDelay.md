# A new project draft can be missing from the first search

## Expectation

A search for the full scope ID should return the draft as soon as the project accepts its fields.

## Observation

The first search after creating [B08-FusionActExtent](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360423106) returned no rows.
A direct lookup using the returned item ID found the draft, assignee, status, session and verification evidence.
A later full scope search returned that same item once.

## Workaround

Keep the item ID from the creation response and read that node directly.
Verify the project, scope and assignees before updating it.
An empty search alone cannot justify a second creation. Retain the [single writer lease](ProjectImportsNeedOneWriter.md) during reconciliation.
