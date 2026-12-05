from struct import pack_into as PackInto

from convert.adapters.solidworks.Config.CutConfig import ReadCutConfig
from convert.adapters.solidworks.Container.Archive import ReadTag
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Resolved.Cut.CutLinks import ReadCutLinks
from convert.adapters.solidworks.Resolved.Cut.CutProof import ReadCutProof


# real archive contradictions must pass through container rebuilding before the public reader sees them
def MakeCutDamage(Source: bytes, DamageKind: str) -> bytes:
    Streams = SldprtArchive.from_bytes(Source).streams
    Member = "Contents/Config-0-ResolvedFeatures"
    Config = ReadCutConfig(Streams["Contents/Config-0"], 19000)
    Links = ReadCutLinks(Streams[Member], Config)
    Proof = ReadCutProof(Links, Config)
    Changed = bytearray(Streams[Member])
    if DamageKind == "order":
        First, Second = Links.BossValue["offset"], Proof.Operation["offset"]
        Changed = Changed[:First] + Changed[Second:] + Changed[First:Second]
    elif DamageKind == "body_owner":
        PackInto(
            "<i",
            Changed,
            Proof.Operation["solid_body"]["end"] - 12,
            Links.Rectangle.FeatureId,
        )
    elif DamageKind == "profile_dependency":
        Offset = Proof.Operation["profile_ref_offset"]
        assert ReadTag(bytes(Changed), Offset).index == Links.CutProfile.ObjectIndex
        PackInto("<H", Changed, Offset, Links.Rectangle.ObjectIndex)
    else:
        raise ValueError("unsupported cut history contradiction")
    Streams[Member] = bytes(Changed)
    Candidate = BuildSldprt(Streams, Template=Source)
    assert SldprtArchive.from_bytes(Candidate).streams == Streams
    return Candidate
