from dataclasses import replace as ReplaceValue
from io import BytesIO

from pytest import mark as TestMark

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeader
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KeywordsStream,
    KResolvedFeaturesStream,
)
from convert.adapters.solidworks.Core.Preparation.Ring.PrepareRing import PrepareRing
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.JoinedBoss.JoinedPrepTests import KJoinStreams
from tests.Convert.Solidworks.RingBoss.MakeRingDoc import MakeRingDoc
from tests.Convert.Solidworks.RingBoss.RingOwners import AssertRing


# neutral parameter order cannot change either driver ownership or the generated archive
@TestMark.parametrize(
    ("NameValue", "Center", "Outer", "Inner", "Depth"),
    (
        ("Ring", (2.0, -3.0), 9.0, 4.0, 8.0),
        ("ShiftedRing", (-7.25, 12.5), 14.5, 6.25, 3.75),
        ("ThinRing", (13.5, 1.75), 8.625, 7.125, 10.25),
    ),
)
def TestRingPart(
    NameValue: str,
    Center: tuple[float, float],
    Outer: float,
    Inner: float,
    Depth: float,
) -> None:
    Model = MakeRingDoc(Center, Inner, Outer, Depth, NameValue)
    assert Model.validate() == ()
    Restored = CadDocument.from_json(Model.to_json())
    Reordered = ReplaceValue(Restored, parameters=Restored.parameters[::-1])
    Destination = rf"C:\KitSdkCandidates\{NameValue}.SLDPRT"
    Settings = WriteOptions(values={"final_destination": Destination})
    Target = BytesIO()
    Candidate = PrepareRing(Model, Target, 1795164617, Settings, MergeRequest=True)
    Repeated = PrepareRing(Reordered, Target, 1795164617, Settings, MergeRequest=True)
    assert Target.getvalue() == b""
    Archive = SldprtArchive.from_bytes(Candidate.BytesValue)
    assert tuple(Archive.streams) == KJoinStreams
    assert all(Archive.streams.values())
    assert Archive.streams == Candidate.StreamsValue == Repeated.StreamsValue
    assert Repeated.BytesValue == Candidate.BytesValue
    for Stream in KJoinStreams[:2]:
        Owner = ReadHeader(Archive.require(Stream), 19000).SelfFile
        assert (Owner.NameValue, Owner.PathValue) == (NameValue, Destination)
    AssertRing(Archive, Model.sketches[0], (Outer, Inner, Depth))


# changing one authored length must leave the other two attached to their original geometry
def TestRingEdits() -> None:
    Settings = WriteOptions(
        values={"final_destination": r"C:\KitSdkCandidates\Ring.SLDPRT"}
    )
    Variants = (
        (MakeRingDoc(), (9.0, 4.0, 8.0)),
        (MakeRingDoc(Outer=11.5), (11.5, 4.0, 8.0)),
        (MakeRingDoc(Inner=5.75), (9.0, 5.75, 8.0)),
        (MakeRingDoc(Depth=6.125), (9.0, 4.0, 6.125)),
    )
    Payloads: list[SldprtArchive] = []
    for Model, Sizes in Variants:
        Candidate = PrepareRing(
            Model, BytesIO(), 1795164617, Settings, MergeRequest=True
        )
        Archive = SldprtArchive.from_bytes(Candidate.BytesValue)
        AssertRing(Archive, Model.sketches[0], Sizes)
        Payloads.append(Archive)
    for Stream in (KeywordsStream, KResolvedFeaturesStream):
        assert len({Entry.require(Stream) for Entry in Payloads}) == len(Variants)
