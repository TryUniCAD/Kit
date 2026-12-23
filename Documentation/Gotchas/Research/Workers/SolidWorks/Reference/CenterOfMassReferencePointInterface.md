# A center-of-mass reference point did not expose IRefPoint

## Expectation

The reference collector grouped ordinary reference points and center-of-mass
reference points under `IFeature.GetSpecificFeature2()` cast to `IRefPoint`.

## Observed behavior

The ordinary reference-point cases passed. The first center-of-mass reference
case failed that cast at frozen source `0153f4d4cf9bdbab4be3dd10ef8d44d6348d3f2f`,
`ReferenceRead.cs:75`. Its saved feature is `Center of Mass Reference Point`,
class `moCenterOfMassRefPoint_c`. The actual returned runtime interface was not
recorded and remains unknown.

The owner requested normal exit, but the process survived the bounded wait and
required exact owned-process termination. The exception bypassed the successful
PowerShell path's garbage-collection calls. That establishes control flow, not
the precise cause of the delayed exit.

## Workaround

Preserve the failed capture and stop native dispatch after forced cleanup.
Qualify the correct feature-specific readback and exception cleanup before a
fresh controlled native attempt. Do not substitute body centroid coordinates
for evidence of the reference feature's identity.

The documented [ICenterOfMass interface](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ICenterOfMass.html)
is accessed through drawing views; its existence alone does not establish a
replacement interface for this part feature. See the
[sanitized failure](../../../../../../re/CadCampaign20261204/ReferenceNative/Window1919/CenterOfMassFailure.json).
