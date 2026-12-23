# A Fusion recipe needs the selected body's input state

## Expectation

A recipe tag's primary label, a cached edge ID, or a feature's final topology appears sufficient to identify its selected input.

## Actual behavior

The campaign offset selects face tag `2` of operation `301` in journal state 21. Its feature ends at state 26. The chamfer selects the intersection of tags `5` and `6` in state 13 and ends at state 14. Its two endpoint face triples distinguish the selected edge without comparing coordinates. The serializer body keys differ between these saves; slots and labels alone do not establish ownership.

A tag can resolve to the wrong entity if component scope, body UUID, operation ownership, or archived revision aliases are ignored. A face's plane origin is also a representation point; it need not equal a native API plane origin to denote the same plane. Unordered endpoint agreement does not establish the chamfer's ordered distance-leg rule.

## Workaround

Bind the recipe's complete tag to the actual selected component/body and exact `startModelHS`. Validate reciprocal feature, body, serializer, operation, topology, and attribute ownership. Resolve edges by owned face and endpoint incidence. Compare geometry only after selection is fixed. Keep saved/API plane origins separate, check normal and incidence, and retain ordered chamfer-leg semantics as unresolved unless independently proven.

The [five-file report](../../../../../re/CadCampaign20261204/FusionSelectionSemantics/Evidence/Report.json) records the source/data pins, all native comparisons, and fifty rejected parsed-document contradictions. The [research guide](../../../../../re/CadCampaign20261204/FusionSelectionSemantics/README.md) defines the bounded contract and unsupported branches. No general production qualification follows from this receipt.
