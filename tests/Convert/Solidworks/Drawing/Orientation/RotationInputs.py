from struct import pack as PackValue

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from tests.Convert.Solidworks.Drawing.Placement.ViewPairInputs import (
    MakeViewPair,
    PlaceDrawing,
)


# the compact identity must remain readable even when the trailer immediately follows its factor
def MakeIdentity(Explicit: bool) -> bytes:
    Direction = PackValue("<3dB", 0.0, 0.0, 1.0, int(Explicit))
    Matrix = PackValue("<9d", 1, 0, 0, 0, 1, 0, 0, 0, 1) if Explicit else b""
    return Direction + Matrix + PackValue("<4d", -0.005, -0.015, 0.01, 1.0)


# a quarter turn about the first axis moves model depth into the sheet vertical coordinate
def MakeTurn() -> bytes:
    Direction = PackValue("<3dB", 0.0, -1.0, 0.0, 1)
    Matrix = PackValue("<9d", 1, 0, 0, 0, 0, -1, 0, 1, 0)
    return Direction + Matrix + PackValue("<4d", -0.005, 0.01, 0.015, 1.0)


# the same display centre on two sheets isolates ownership from the definition transform count
def OrientDrawing(
    Records: bytes, Multiple: bool = False, Scale: float = 2.5
) -> tuple[bytes, int]:
    Display = MakeViewPair(0.125, 0.0625, Scale)
    Payload = (
        PlaceDrawing("coincident", Display + Display)
        if Multiple
        else PlaceDrawing("orient-front", Display)
    )
    Streams = SldprtArchive.from_bytes(Payload).streams
    Definition = Streams["Contents/Definition"]
    Prefix = Definition[:-10] + b"gap"
    Streams["Contents/Definition"] = Prefix + Records + Definition[-10:]
    return BuildSldprt(Streams, Template=Payload), len(Prefix)


# both damaged frames borrow valid neighbouring bytes without damaging the root itself
def OverlapDrawing(Explicit: bool, AtStart: bool) -> bytes:
    Payload, _ = OrientDrawing(b"")
    Streams = SldprtArchive.from_bytes(Payload).streams
    Definition = Streams["Contents/Definition"]
    ClassName = b"moDrawing_c"
    Prefix = Definition[: Definition.index(ClassName) + len(ClassName)]
    Record = MakeIdentity(Explicit)
    if AtStart:
        BodyBytes = Record[1:] + Definition[-10:]
    else:
        BodyBytes = Record[:-8] + bytes.fromhex("af0d00000000f03f0000")
    Streams["Contents/Definition"] = Prefix + BodyBytes
    return BuildSldprt(Streams, Template=Payload)
