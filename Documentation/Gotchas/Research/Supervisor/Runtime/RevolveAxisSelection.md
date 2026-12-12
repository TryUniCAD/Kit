# Select a revolution axis before feature creation

The typed builder previously assumed that selecting a sketch also selected its construction axis.
The [vendor API contract](https://help.solidworks.com/2021/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IFeatureManager~FeatureRevolve2.html) requires a separate axis selection with mark 4 or 16.

Incident cut cases returned a null feature after a healthy leading control.
The same incident also contains completed first phases for three other revolution variants.
These observations do not establish that every variant fails or prove the null return's complete cause.

Select the sketch's unique construction line explicitly before feature creation.
Keep native acceptance pending until measured controls, geometry, feature history, and dimension edits pass.
See the [recorded analysis](../../../../../re/solidworks/authoring/RevolveAxisSelection.md).
