# Jog insertion uses different units and codes from its definition

`IModelDoc2.InsertSheetMetalJog` takes its angle in degrees, while `IJogFeatureData.JogAngle` reads radians. Passing radians asks for a jog of about 1.6 degrees and no usable feature results.

The position codes also differ. Observed in SOLIDWORKS 34.4.1:

| Argument | Inserted | Read back |
| --- | --- | --- |
| Dimension position | 0 | -1 |
| Dimension position | 1 | 2, outside offset |
| Dimension position | 2 | 1, inside offset |
| Dimension position | 3 | 3, overall |
| Bend position | n | n + 1 |

An unflipped jog moves the sheet against the fixed face normal. For a 1 mm sheet with a 5 mm offset, the outside offset gives an overall height of 6 mm, the inside offset 7 mm and the overall position 5 mm. See [InsertSheetMetalJog](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDoc2~InsertSheetMetalJog.html).
