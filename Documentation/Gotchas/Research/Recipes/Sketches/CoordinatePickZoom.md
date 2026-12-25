# Coordinate picks depend on the sketch zoom

`IModelDocExtension.SelectByID2` with an empty name picks by coordinates and uses a tolerance in screen pixels. In a zoomed-out view, one pick on a 30 by 20 mm rectangle selected all four edges and still returned true. A second appended pick then failed.

Select a known sketch segment through its own `Select4` call. When a command needs a pick point, check the selected count as well as the return value. This was observed in SOLIDWORKS 34.4.1. See [SelectByID2](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDocExtension~SelectByID2.html).
