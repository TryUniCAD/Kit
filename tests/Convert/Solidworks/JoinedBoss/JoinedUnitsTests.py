from dataclasses import replace as ReplaceValue
from io import BytesIO

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    PrepareJoined,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Solidworks.JoinedBoss.JoinedGraph import AssertChain, ReadBossDepth
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import (
    KStockBounds,
    MakeJoinedDoc,
)


# the typed end and its driving parameter must agree before the writer can preserve their metre value
def WithMetres(Model: CadDocument, Metres: float) -> CadDocument:
    Plate, Raised = Model.feature_timeline
    First, Second = Model.parameters
    EndSpec = Plate.definition
    assert isinstance(EndSpec, ExtrudeFeature)
    Length = ReplaceValue(First.value, value=Metres, unit="m")
    Changed = ReplaceValue(Plate, definition=ReplaceValue(EndSpec, length=Length))
    return ReplaceValue(
        Model,
        feature_timeline=(Changed, Raised),
        parameters=(ReplaceValue(First, value=Length), Second),
    )


# this metre depth differs by one binary step from its millimetre counterpart while the other driver stays unchanged
def TestJoinedUnits() -> None:
    Plate: KStockBounds = (-14.25, -9.5, 32, 24, 6.37)
    Raised: KStockBounds = (0, 0, 21.75, 12, 14.5)
    Model = MakeJoinedDoc("JoinMixed", Plate, Raised)
    Settings = WriteOptions(
        values={"final_destination": r"C:\KitSdkCandidates\JoinMixed.SLDPRT"}
    )
    Exact = 0.00637
    Scaled = Plate[4] * 0.001
    assert Exact != Scaled
    for InputDoc, Expected in ((Model, Scaled), (WithMetres(Model, Exact), Exact)):
        Restored = CadDocument.from_json(InputDoc.to_json())
        Candidate = PrepareJoined(Restored, BytesIO(), 1795164617, Settings)
        Linked = ReadNativeLink(SldprtArchive.from_bytes(Candidate.BytesValue), 0)
        First, Profile, Second = (
            RequireNative(Entry) for Entry in Linked.ResolvedValue.RootsValue[-3:]
        )
        EndSpec = RequireNative(First.FieldsValue["f818"], "moEndSpec_c")
        BaseDrive = ReadDepthOwner(Linked, RequireNative(EndSpec.FieldsValue["f18"]))
        JoinDrive = ReadBossDepth(Linked, Profile, Second, Raised)
        assert BaseDrive.DepthValue.name == "D1"
        assert BaseDrive.DepthValue.native_value == Expected
        assert BaseDrive.Parameter is not JoinDrive.Parameter
        AssertChain(Linked, First, Second)
