# A shared part path does not select a configuration

Two component definitions can request different configurations of the same
part. The old path-only grouping read the first configuration and assigned
that document and its bodies to every definition. A missing second selection
could appear resolved. Reversing the definitions could instead prevent the
valid selection from loading.

Group the part definitions by path and exact requested configuration.
Only publish a named link if that configuration is uniquely active in the
loaded document. Check the [definition's document ID](../../../../../../src/convert/adapters/solidworks/Assembly/PartSelections.py)
when following links. The file hash alone cannot identify a selected view,
and two different paths can contain the same bytes.

The [SDK cases](../../../../../../tests/Convert/Solidworks/Assembly/PartConfigTests.py)
cover both definition orders and document identity after JSON reconstruction.
Native multi-configuration geometry remains unverified.
