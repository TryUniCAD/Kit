# Metre rounding can hide a tangent or a conflicting pocket driver

## Expectation

Checking the converted sketch and driver should also establish the original wall clearance and radius.

## Actual behavior

A stock wall at 13 mm touches a circle centred at 2 mm with an 11 mm radius.
In binary64 the scaled centre plus scaled radius is 0.013 m and the scaled wall is 0.013000000000000001 m.
That difference looks like positive clearance.
Conversely, 7.8203125 mm and 7.820312500000001 mm can become the same metre value.

## Workaround

Compare the sketch and its radial driver in the original millimetres and check clearance there.
Repeat the clearance and size checks after conversion so the serialized model also retains the wall and agrees with the driver.
The [preparation cases](../../../../../../tests/Convert/Solidworks/PocketWriting/PocketGuardTests.py) include both boundaries.
