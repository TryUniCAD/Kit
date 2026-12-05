# SOLIDWORKS surface plane parameters put the normal first

## Expectation

A planar surface parameter array might start with its origin, like the cylindrical surface parameter array.

## Actual contract

`ISurface.PlaneParams` returns six values: the normal followed by the root point.
The root point uses metres.
`ISurface.CylinderParams` instead starts with its origin, followed by its axis and radius.

The first reference-capture verifier draft used the wrong planar root offset.
Official API documentation identified the error before native qualification.
No native measurement pass depended on that draft.

## Workaround

Read planar root coordinates from indexes three through five.
Keep the surface array distinct from the reference plane transform.
Compare plane incidence, because the root point can move within the same plane.

See the [plane contract](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISurface~PlaneParams.html)
and [cylinder contract](https://help.solidworks.com/2016/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.isurface~cylinderparams.html).
