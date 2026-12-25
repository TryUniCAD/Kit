# Boundary insertion can return null or twist without an error

`IFeatureManager.InsertNetBlend2` can create the feature and still return null. Compare the feature tree before and after and require exactly one new boundary feature with the requested profiles.

Selecting one closed profile as a contour and the other as a sketch twists the blend. Two parallel squares gave a 90 degree twist with no error: the solid measured 1666.67 mm³ instead of 2333.33 mm³. Contours on both sides, or sketches on both sides, gave the correct solid at every pick point tried.

The mix came from comparing pick points in the wrong space. A contour pick reads back in model coordinates, while a sketch segment pick reads back in sketch coordinates. On an offset plane the two differ, so the contour was rejected and the selection fell back to the sketch. This was observed in SOLIDWORKS 34.4.1. See [InsertNetBlend2](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeatureManager~InsertNetBlend2.html).
