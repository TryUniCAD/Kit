# Making a sketch path returns false and blocks later fixing

`ISketchManager.MakeSketchChain` returns false although the path is created. The capture compares the native path memberships before and after instead of trusting the return value. Calling it again on an existing path would hide a failure, so the state must be absent beforehand.

A segment that already belongs to a path silently refuses `sgFIXED`. Fix the segments first and create the path afterwards. This was observed in SOLIDWORKS 34.4.1. See [MakeSketchChain](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchManager~MakeSketchChain.html).
