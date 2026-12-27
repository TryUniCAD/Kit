# Dynamic mirror reports false while it works

`ISketchManager.SetDynamicMirror` and `GetDynamicMirror` both return false even when the next drawn segment is mirrored. Treating the return value as the result rejects a working command. The capture draws the segment, then requires two added segments and new symmetric relations. This was observed in SOLIDWORKS 34.4.1. See [SetDynamicMirror](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchManager~SetDynamicMirror.html).
