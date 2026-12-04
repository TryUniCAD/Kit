from pathlib import Path as FilePath

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive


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
    else:
        raise ValueError("unsupported rectangle history contradiction")
    Candidate = BuildSldprt(Streams, Template=Source)
    assert SldprtArchive.from_bytes(Candidate).streams == Streams
    return Candidate
