from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive


# write refusal controls need genuinely unsupported ownership after empty native managers become qualified
def RejectPartProps(SourceValue: bytes) -> bytes:
    Archive = SldprtArchive.from_bytes(SourceValue)
    Streams = dict(Archive.streams)
    Manager = Streams["Contents/CusProps"]
    if not Manager or Manager[-1] != 0:
        raise ValueError(
            "property refusal fixture requires the native zero policy flag"
        )
    Streams["Contents/CusProps"] = Manager[:-1] + b"\x01"
    return BuildSldprt(Streams, Template=SourceValue)
