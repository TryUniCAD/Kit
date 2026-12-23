# Shell creation returns void and direction readback is an integer

Expectation: a shell insertion returns a feature/bool, and the typed direction matches its Boolean creation argument. The official API instead declares void InsertFeatureShell(thicknessMetres, outwardBool), requires removed-face selection mark1, and represents IShellFeatureData.Direction as integer0 inward or1 outward.

Recover exactly one newly added typed Shell feature from an independently captured pre-call tree identity roster; refuse absent/ambiguous deltas. Read back typed direction0, actual removed-face geometry/body and alternate-thickness count under AccessSelections. Do not infer success from the void call or treat shell thickness as an extrusion thin-wall field. Native proof remains required.

[Creation contract](https://help.solidworks.com/2018/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.imodeldoc2~insertfeatureshell.html) · [Direction property](https://help.solidworks.com/2020/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IShellFeatureData~Direction.html)
