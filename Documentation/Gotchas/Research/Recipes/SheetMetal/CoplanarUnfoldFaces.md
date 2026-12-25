# Unfolded sheets keep separate coplanar faces

After an unfold, the flat outline consists of several coplanar faces, one for each source feature and bend. Choosing the fixed face by plane alone is ambiguous. Choose it by plane and owning feature, and measure the outline from the edges that only one face of the coplanar set uses.

A native `Fold` lists the refolded bends as parents and does not list the `UnFold`. Tie the pair by tree order, shared bends and the measured unfolded state. The hidden `Bounding-Box` sketch of the flat pattern is suppressed in a healthy part. This was observed in SOLIDWORKS 34.4.1. See [InsertSheetMetalUnfold](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDoc2~InsertSheetMetalUnfold.html).
