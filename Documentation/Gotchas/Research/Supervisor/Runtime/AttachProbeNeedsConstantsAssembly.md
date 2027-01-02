# The attachment probe needs the SOLIDWORKS constants assembly

The Windows [attachment probe](../../../../../tests/Research/Inference/Authoring/Recipes/Windows/AttachProbe.ps1) compiles the retained worker before it starts a test-owned window.
Loading `SolidWorks.Interop.sldworks.dll` alone leaves `SolidWorks.Interop.swconst` unresolved and stops the probe at `Add-Type`.

Supply the installed `api/redist` copy of `SolidWorks.Interop.sldworks.dll` to the probe.
The probe loads and references the sibling `SolidWorks.Interop.swconst.dll`, as the capture compile check does.
