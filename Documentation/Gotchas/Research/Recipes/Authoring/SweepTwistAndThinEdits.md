# Sweep settings that can change after creation

`ISweepFeatureData.ThinFeature` applies only while a sweep is created, so an existing sweep cannot become thin. A twist can be added later, but the calls depend on each other.

1. `AlignWithEndFaces` must be false for a constant twist.
2. `TwistControlType` must be `swTwistControlConstantTwistAlongPath` before `SetTwistAngle`, which is not valid with any other type. The angle is in radians.
3. To remove the twist, set the angle to zero while the type is still constant twist, then return the type to `swTwistControlFollowPath`.

The angle has no meaning for the other types, so the reader reports zero unless the type is constant twist.

A twisted round boss has the same shape as a straight one, but SOLIDWORKS may store its side as an approximated surface instead of a cylinder. The checker judges that face by points on its own surface.
