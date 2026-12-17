# Feature creation logs include deletion actions

A feature log can contain several stamps. The first stamp word identifies
the action. The next word carries flags. Treating the first two words as
an action-list index can reject a valid deletion at index one or a
creation with flag one.

Read the counted, typed log and match the operation string to the action.
Take the feature ID and name from the parent log after its stamp list.
Use the creation stamp for a surface reference time. See the
[record evidence](../../../../re/solidworks/records/AxisHeaderCreations.md).
