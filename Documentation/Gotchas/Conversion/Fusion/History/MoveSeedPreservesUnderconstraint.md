# Move seed preserves underconstraint and captions

The API-authored Move seed is rectangular at its saved values but contains one coincidence and two driving dimensions. The existing constrained-rectangle strict profile requires five rules. Reusing its assumptions would add four horizontal/vertical constraints that the source never contained.

The saved height dimension measures the right-hand edge, rather than an origin-anchored side. Its two actual point operands and reciprocal parameter binding determine its meaning. The common caption point `(4.5,2.5,0)` cm is not the width midpoint; recentering it would change source annotations.

`CheckMoveSketch` validates each dimension's native edge, axis, signed length, current binding, cached measurement, annotation plane, extension points, caption alignment, colors and observer frame. It retains exactly the coincidence and two dimensions, plus the complete native state, and explicitly records underconstraint. It never sets cached point flags to imply missing constraints.

[Real archive tests and evidence](../../../../../re/CadCampaign20261204/FusionMoveSemantics/StrictGate/README.md) include malformed kinds, bindings, note lengths and attribute-root owners. This does not grant a Move writer or broader solver qualification.
