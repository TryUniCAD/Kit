# Creation stamps can tie

Feature references carry the creation time of the feature in whole seconds. Two features made in the same second have the same stamp.

In `loft-centerline`, the second profile and the centreline both have `2e33286b`. The reader wanted strictly rising stamps, so one tie removed every input of the loft. `sweep-thin` lost its path and profile in the same way.

Do not accept ties for every feature. A sheet metal bend also carries references that SOLIDWORKS does not list as its parents, and a tie there adds false inputs. This was seen in `sm-jog`, `sm-sketched-bend` and `sm-lofted-bend`. The reader accepts a tie only for `moBlend_c` and `moSweep_c`, where the native feature tree confirms the inputs.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedSketchShapes.md) for the evidence and limits.
