# A node field type does not enforce its concrete class

## Expectation

A `NativeField` node declaration with a `TypeValue` should reject a target of another concrete class.

## Actual behavior

`ReadValueMut` passes node fields to the shared object reader without checking `TypeValue`. The declaration describes the expected type; actual runtime schema admission still follows the serialized object tag and shared map. A separately admitted class can therefore reach the following fields unless the owning layout checks it.

The existing saved sketch-anchor head performs an explicit `class_of` test. The offset-plane parent wrapper needs its own test for `moCompRefPlane_c`. Reusing the generic wrapper tail or changing only the declared type would not establish this boundary.

## Required guard

Place the source-specific concrete-class refusal immediately after the actual pointer read and before the wrapper tail. Keep the existing sketch-anchor check and all archive-context guards. Do not widen a shared target policy to admit another owner.

[The offset-plane source graph change](../../../../Changes/Solidworks/Inspection/Parts/SolidworksOffsetPlaneSourceGraph.md) and [the source grammar proposal](../../../../../re/CadCampaign20261204/SolidWorksOffsetPlaneSemantics/SourceGrammarProposal.md) record the bounded implementation and matching-loader evidence. Grammar closure does not qualify the plane's portable edit semantics.
