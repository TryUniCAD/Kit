from pathlib import Path as FilePath

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Parasolid import DecodePartition


# real archive contradictions exercise the complete semantic admission rather than isolated boolean helpers
def DamageRectangle(Source: bytes, BossFile: FilePath, Scenario: str) -> bytes:
    Streams = SldprtArchive.from_bytes(Source).streams
    if Scenario in ("body", "history"):
        Member = (
            "Contents/Config-0-Partition"
            if Scenario == "body"
            else "Contents/Config-0-ResolvedFeatures"
        )
        Streams[Member] = SldprtArchive.from_bytes(BossFile.read_bytes()).require(
            Member
        )
    elif Scenario == "unknown_owner":
        Member = "swXmlContents/KeyWords"
        assert Streams[Member].count(b"</Keywords>") == 1
        Streams[Member] = Streams[Member].replace(
            b"</Keywords>",
            b'<Feature id="7001" Name="ForeignModelingOwner" Type="ForeignBodyFeature"/></Keywords>',
        )
        Streams["Contents/Config-0-Partition"] += b"retained opaque state"
    elif Scenario in ("unowned_tail", "missing_history"):
        Member = "Contents/Config-0-Partition"
        if Scenario == "unowned_tail":
            Streams[Member] += b"retained opaque state"
        else:
            _, History = DecodePartition(Streams[Member], Member)
            Streams[Member] = Streams[Member][: History.wrapper_offset]
    else:
        raise ValueError("unsupported rectangle history contradiction")
    Candidate = BuildSldprt(Streams, Template=Source)
    assert SldprtArchive.from_bytes(Candidate).streams == Streams
    return Candidate
