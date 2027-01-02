# A historical display path can also name a local component

A label such as `A-1@Old/B-1@Sub` appears to describe child B under A. The display reader can still resolve that hierarchy when the root caption has changed to New. But a local instance with the alias `a-1@old/b-1` under the same root can account for the same characters. Splitting at every separator can assign the cached faces to the wrong part.

Use an unambiguous current path when available. For a historical path, compare the definition reached by each longer local spelling with the definition at the end of the corresponding path segment. Reject competing definitions. If a stale name no longer matches either spelling, keep the numbered display record separate from the preceding faces even when its owner remains unknown.

The [archive contrasts](../../../../../../tests/Convert/Solidworks/Assembly/MeshOwners/MixedLabelTests.py) edit the disclosed #404 assembly. They exercise ambiguous inputs without assuming that SOLIDWORKS lets an author type every separator into a component name.
