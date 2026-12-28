# Retain the measured sketch support across JSON

The ordinary SOLIDWORKS part constructor requires an unextended sketch. Reusing the constructor directly as a Kit JSON export looks sufficient because it includes the support plane and the sketch's plane ID.

The [cold projection](../../../../src/convert/adapters/solidworks/Core/Preparation/Readback/ReadColdSketch.py) deliberately removes sketch attributes. The [registry](../../../../src/convert/adapters/registry/SupportWrite.py) also checks the origin of a SOLIDWORKS sketch support. A plane ID by itself cannot meet that check. Passing the support attribute directly to the [line constructor](../../../../src/convert/adapters/solidworks/Archive/Construction/Part/Neutral/ReadLineLoop.py) fails its separate restriction on extra sketch state.

The [measured JSON route](../../../Changes/Commands/Parts/SolidworksMeasuredJson.md) retains the source's verified plane reference after full regeneration. On return, validate support before building a temporary constructor and require complete projected equality with the new native read. A marker alone cannot prove a reference. [Process coverage](../../../../tests/Convert/Solidworks/PlainWriting/ColdPartGuardTests.py) removes the evidence and checks that the destination survives.
