# A thin solid sweep refuses an open profile

`IFeatureManager.InsertProtrusionSwept4` creates no feature from an open line profile with thin walls. The same line and path work as a surface sweep, and a closed circle works as a thin solid sweep. Thin type 0 adds the wall outside the closed profile. This was observed in SOLIDWORKS 34.4.1. See [InsertProtrusionSwept4](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeatureManager~InsertProtrusionSwept4.html).
