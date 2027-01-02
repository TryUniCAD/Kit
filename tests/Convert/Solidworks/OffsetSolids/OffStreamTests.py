from dataclasses import replace as Replace
from io import BytesIO

from pytest import mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.MakeOffPart import (
    MakeOffPart,
)
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import (
    KGhostPartition,
    KResolvedFeaturesStream,
)
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PlanOffPart import (
    PlanOffPart,
)
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from tests.Convert.Solidworks.OffsetSolids.AlterOffMut import AlterOffMut
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import ReadOffsetCase


# a reordered feature stream must invalidate the offset design even when raw extraction cannot load any bodies
def AssertOffOrder(Control: bytes, Changed: bytes) -> None:
    DesignOnly = ReadOptions(include_brep=False, extract_raw_brep=True)
    Reader = SldprtAdapter()
    Design = Reader.read(Control, DesignOnly)
    assert Design.brep is None and not Design.brep_payloads
    assert (
        Design.support_planes
        == Reader.read(Control, ReadOptions(include_brep=False)).support_planes
    )
    with ExpectError(SldprtFormatError):
        _ = Reader.read(Changed, DesignOnly)


# a readable container with conflicting ownership or history cannot prove the generated design or its derived body
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Change", ("order", "time", "support", "distance", "cache"))
def TestOffStreams(Change: str, Quick: bool) -> None:
    Source, Epoch, Options = ReadOffsetCase("Top", Quick)
    Prepared = PrepareOffPart(Source, BytesIO(), Epoch, Options)
    Payload = Prepared.BytesValue
    Streams = SldprtArchive.from_bytes(Payload).streams
    Control = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Control, source_format="solidworks.sldprt").brep is not None
    if Change == "order":
        Streams[KResolvedFeaturesStream] = Streams.pop(KResolvedFeaturesStream)
    elif Change == "cache":
        Streams[KGhostPartition] = b"extra"
    elif Change == "time":
        Later = PrepareOffPart(Source, BytesIO(), Epoch + 3600, Options)
        Streams["Header2"] = Later.StreamsValue["Header2"]
    else:
        Streams[KResolvedFeaturesStream] = AlterOffMut(Prepared, Change)
    Changed = BuildSldprt(Streams, Template=Payload)
    assert Changed != Control
    if Change == "order":
        AssertOffOrder(Control, Changed)
    for Geometry in (False, True):
        with ExpectError(SldprtFormatError):
            _ = OpenDocument(
                Changed, source_format="solidworks.sldprt", include_brep=Geometry
            )
        Partial = OpenDocument(
            Changed,
            source_format="solidworks.sldprt",
            strict=False,
            include_brep=Geometry,
        )
        assert Partial.brep is None and not Partial.brep_payloads
        assert Partial.metadata["solidworks_source_bytes"] == Changed
        for Stock in Partial.bodies:
            assert Stock.topology.volume is None and Stock.topology.surface_area is None
            assert "solidworks.body_centroid_mm" not in Stock.attributes


# rebuilding a consistent stream set must still reject a sketch and its boss sharing the same native name
def TestOffOwners() -> None:
    Source, Epoch, _ = ReadOffsetCase("Front")
    PlanValue, Datum = PlanOffPart(Source)
    Recipe = MakePartRecipe(PlanValue, Epoch)
    Control = MakeOffPart(PlanValue, Datum, Recipe)
    assert (
        OpenDocument(Control.BytesValue, source_format="solidworks.sldprt").brep
        is not None
    )
    Changed = Replace(PlanValue, SketchName=PlanValue.FeatureName)
    Candidate = MakeOffPart(Changed, Datum, Recipe)
    for Geometry in (False, True):
        with ExpectError(SldprtFormatError):
            _ = OpenDocument(
                Candidate.BytesValue,
                source_format="solidworks.sldprt",
                include_brep=Geometry,
            )
