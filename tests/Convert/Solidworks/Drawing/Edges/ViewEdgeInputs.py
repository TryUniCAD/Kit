from struct import pack as PackValue

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive


# the first two segments share a vertex and the optional third distinguishes a second block
def MakeSegments(Third: bool = False) -> bytes:
    First = (-0.005, 0.014, -0.014)
    Second = (0.017, 0.018, -0.015)
    ThirdPoint = (0.013, 0.019, -0.002)
    Fourth = (0.001, 0.011, -0.008)
    Records = [
        PackValue("<6d", *First, *Second),
        PackValue("<6d", *Second, *ThirdPoint),
    ]
    if Third:
        Records.append(PackValue("<6d", *ThirdPoint, *Fourth))
    return PackValue("<I16x", len(Records)) + bytes(156).join(Records)


# independent labels allow the same complete geometry to test competing view identities
def MakeEdgeName(Index: int, Model: str = "poly5a", Suffix: str = "") -> bytes:
    Label = f"{Model}-{Index}@Drawing View{Index}{Suffix}".encode("utf-16le")
    return PackValue("<BHB", 255, 65534, len(Label) // 2) + Label + bytes(4)


# changing only the vertex buffer keeps every other saved drawing record independent
def AddEdgeBlocks(Payload: bytes, Blocks: bytes) -> bytes:
    Streams = SldprtArchive.from_bytes(Payload).streams
    Streams["Contents/VBLists"] = Blocks
    return BuildSldprt(Streams, Template=Payload)
