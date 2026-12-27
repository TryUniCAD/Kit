# Sweep sources can fail IsSame and lose their marks

`ISldWorks.IsSame` can report 0 for a sweep profile that was reached through another wrapper. Compare persistent references with `IsSamePersistentID` before calling the source different.

A reopened sweep cut can also expose its definition sources without any marked selection. An empty marked list is accepted only when the definition proves identity by feature or persistent reference. A marked source that differs is still rejected. This was observed in SOLIDWORKS 34.4.1. See [IsSamePersistentID](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDocExtension~IsSamePersistentID.html).
