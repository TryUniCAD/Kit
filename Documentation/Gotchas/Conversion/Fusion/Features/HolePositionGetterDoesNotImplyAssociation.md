# Hole position coordinates do not identify association

`HoleFeature.position` gives the physical position, but its coordinates do not distinguish a literal point from an associative vertex. The historical API setter ledger cannot establish the positioning type of a reopened feature.

Read `HoleFeature.holePositionDefinition`, cast its actual type, and inspect `PointHolePositionDefinition.point`. The three measured controls return `Point3D`, not `BRepVertex`, at `(10,10,10)` mm. [Autodesk's setter contract](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/HoleFeatureInput_setPositionByPoint.htm) distinguishes the non-associative point form from a vertex association. This is a measured branch, not a general mapping for unobserved positioning modes.

The same definition's `planarEntity` gives the support. Its origin is `(20,10,10)` mm, a different point on the plane. Preserve the actual point, source support, UV frame and physical drilling direction separately. Do not substitute the plane origin or infer association from geometry or names. [Getter evidence](../../../../../re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Native/README.md) binds every source and readback.
