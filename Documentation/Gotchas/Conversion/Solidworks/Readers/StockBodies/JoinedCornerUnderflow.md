# A translated corner can round to the origin in metres

A finite millimetre coordinate can disappear when multiplied by 0.001. The smallest positive binary64 value and its negative become signed zero. Both lines at that corner still meet and both converted points can agree with the origin of the stock. Testing only the converted origin would permit an offset sketch to describe a different plate.

Reject a nonzero coordinate that becomes zero in [the joined loop check](../../../../../../src/convert/adapters/solidworks/Core/Preparation/Joined/CheckJoinLoop.py). The shared endpoints already have to agree in millimetres. Check every starting corner of that closed loop. Keep exact zero legal.

[The axis origin cases](../../../../../../tests/Convert/Solidworks/JoinedAxisEdits/AxisLimitsTests.py) include the adjacent binary64 values on opposite sides of zero in separate edits. The Windows exports predate the added rejection cases. These cases run in merge queue integration.
