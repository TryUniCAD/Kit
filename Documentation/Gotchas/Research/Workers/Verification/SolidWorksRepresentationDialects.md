# Archive labels and API inventories use different representations

The initial automated campaign expected SDK feature labels to equal `IFeature.GetTypeName2` results.
The SDK instead retained archive labels such as `Sketch`, while the API returned `ProfileFeature`.
Decoded document records also included presentation entries absent from the API operational tree.
This produced false feature inventory failures despite matching authored features.

Sketch enumeration exposed another difference.
The API returned line endpoint points as local sketch entities.
The SDK retained endpoint aliases, inferred joins and external origin references.
The comparator also applied ordered structural equality to nested constraint operands, bypassing its existing line-orientation comparison.

Use the explicit native semantic projection.
Keep authored feature order, names, suppression, supports, parameter bindings and constraint operands checked.
Validate inferred joins and preserve ambiguity failures instead of deleting arbitrary coincident entities.
An implicit ordinary extrusion direction follows its bound sketch support normal.

The regression [provenance](../../../../../tests/CliResearch/NativeVerification/SolidWorks/Evidence.json) binds the licensed observations to their source hashes.
The [change entry](../../../../Changes/Research/Automation/SolidWorksSemanticProjection.md) records the correction and verification limits.
