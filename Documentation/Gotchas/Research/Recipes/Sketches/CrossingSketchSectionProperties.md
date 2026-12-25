# Section properties fail when sketch curves cross

`IModelDocExtension.GetSectionProperties2` returns status 3 for a sketch whose curves cross, even though its native regions are valid. The capture then sums the exact line and arc area of each region boundary and records `section_area_source`, so the source of the number stays visible. This was observed in SOLIDWORKS 34.4.1. See [GetSectionProperties2](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDocExtension~GetSectionProperties2.html).
