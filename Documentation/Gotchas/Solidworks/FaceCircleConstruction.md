# Profile discovery and circle construction state

The circle in an up-to-plane face sketch can have two support markers
between its rim and closure. The profile finder did not recognize that
layout and marked the remaining sketch entities as construction geometry.
The native reopen reported an active circle. Check the original role,
center and rim references before projecting the construction flag.
Keep unsupported profile membership separate from entity role.

See the [measured comparison](../../Changes/Research/Readers/SolidWorks/FeatureOwnership/FaceCircleRole.md).
