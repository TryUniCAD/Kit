# Absolute raised depth sets both endpoints of the finite axis

The principal planes still intersect on the same line after a joined boss changes height. Carrying the old line segment forward can leave a well-formed reference with a stale display extent. Using the exposed height above the plate introduces a second error. Changing only the plate thickness would then move both endpoints.

For the generated origin plate, the [axis calculation](../../../../../../src/convert/adapters/solidworks/Core/Preparation/JoinedAxis/CheckAxisStep.py) uses the raised boss's blind depth measured from Front. Check the original line and its directed plane picks before editing. Regenerate its endpoints from the new driver in metres, then divide by 0.001. Keep the original depth in metres for undo. Even converting 0.00637 m to a displayed 6.37 mm and multiplying back by 0.001 gives a different binary64 value.

The [edit records](../../../../../Changes/Commands/Parts/SolidworksJoinedAxisEdits.md#evidence) separate plate edits, raised edits, footprint changes and combined growth. The [stale endpoint contrast](../../../../../../tests/Convert/Solidworks/JoinedAxisEdits/AxisLimitsTests.py) also covers a one-step change to the original endpoint.
