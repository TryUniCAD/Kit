from io import BytesIO

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Resolved.WriteResolMut import WriteResolMut
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    PrepareJoined,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from tests.Convert.Solidworks.JoinedBoss.JoinedGraph import AssertChain
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import MakeJoinedDoc


# each emission must start with the actual configuration map and the fresh part grammar
def EmitJoined(Linked: NativeLink) -> bytes:
    Resolved = Linked.ResolvedValue
    Payload, _ = WriteResolMut(
        Resolved.RootsValue,
        Resolved.ExtraFields,
        Resolved.VersionValue,
        Linked.ConfigValue.MapValue,
        Resolved.ContextValue,
        WriteSource=False,
    )
    return Payload


# only a later joined boss with the ordinary presence flag can consume an earlier output atom
@TestMark.parametrize(
    "PlateInput", (True, False), ids=("self-consuming-plate", "invalid-join-flag")
)
def TestJoinedAtoms(PlateInput: bool) -> None:
    Model = MakeJoinedDoc("AtomPair", (0, 0, 46, 28, 4), (7, 5, 23, 16, 11))
    Settings = WriteOptions(
        values={"final_destination": r"C:\KitSdkCandidates\AtomPair.SLDPRT"}
    )
    Candidate = PrepareJoined(Model, BytesIO(), 1795164617, Settings)
    Archive = SldprtArchive.from_bytes(Candidate.BytesValue)
    Linked = ReadNativeLink(Archive, 0, ReadSource=False)
    Roots = Linked.ResolvedValue.RootsValue
    Plate = RequireNative(Roots[-3], "moExtrusion_c")
    Raised = RequireNative(Roots[-1], "moICE_c")
    AssertChain(Linked, Plate, Raised)
    assert EmitJoined(Linked) == Archive.require(Linked.StreamName)
    if PlateInput:
        Plate.FieldsValue.update(has_f530=1, f530=Plate.FieldsValue["f528"])
    else:
        Raised.FieldsValue["has_f530"] = 2
    with ExpectError(BodyUnsupported, match="alternate moAtomFeature_c Branch"):
        _ = EmitJoined(Linked)
