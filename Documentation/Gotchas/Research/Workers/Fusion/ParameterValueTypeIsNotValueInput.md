# Parameter value types do not identify ValueInput objects

A trace serializer used the presence of `valueType` to recognize a Fusion `ValueInput`.
A native `ModelParameter` also has that property, but it does not expose `stringValue`.
Both hole and chamfer capture failed while recording a seed dimension assignment.
Healthy controls remained valid, and the complete failed call traces were retained.

Select `ValueInput` serialization by its exact `adsk::core::ValueInput` object type.
Retain ordinary parameter identity and name through the generic object descriptor.
Keep native authoring failures distinct from decoder acceptance.

See the [ValueTypes documentation](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/core_ValueTypes.htm)
and the [failed native pilot](../../../../../re/CadCampaign20261204/FusionPilotInitial/Report.json).
