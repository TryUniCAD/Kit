# An upper shell opening requires a forward stock

The blind extrusion planner accepts both directions. The [shell planner](https://github.com/TryUniCAD/Kit/blob/1f522880d25e725482a2b423b0ae08b759a4c5fe/src/convert/adapters/solidworks/Core/Preparation/Shells/PlanOpenShell.py) previously checked the plane, configuration and wall limits without checking the stock direction. A `face:1` selection identifies the end of the extrusion. A reverse extrusion ends below the sketch, so treating that selection as the upper opening would remove the wrong cap.

Require a forward boss before constructing the opening. The [preparation case](../../../../../tests/Convert/Solidworks/PartConversion/ShellSolid/ShellGuardTests.py) changes just the stock direction. The [geometry cases](../../../../../tests/Convert/Solidworks/PartConversion/ShellSolid/CheckShellRim.py) locate the opening at the full forward depth. A standalone reversed blind boss remains a separate supported reader case.
