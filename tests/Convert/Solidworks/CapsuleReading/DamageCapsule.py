from dataclasses import replace as Replace
from io import BytesIO

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.CapsuleGraph import (
    CapsuleGraph,
)
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KeywordsStream,
    KGhostPartition,
    KResolvedFeaturesStream,
)
from convert.adapters.solidworks.Core.Preparation.Capsules.PrepareCapsule import (
    PrepareCapsule,
)
from tests.Convert.Solidworks.CapsuleReading.CapReadOptions import CapReadOptions
from tests.Convert.Solidworks.CapsuleWriting.CapsulePrepTests import PrepareProfile
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import MakeCapsuleDoc
from tests.Convert.Solidworks.OffsetSolids.AlterOffMut import OffResolved


# a clean repack separates container changes from conflicting timestamps identities stream order and arc endpoints
def DamageCapsule(Change: str, Quick: bool) -> bytes:
    Source = MakeCapsuleDoc("Top")
    Options = CapReadOptions(Source, Quick)
    Epoch = 1794700000
    Prepared = PrepareCapsule(Source, BytesIO(), Epoch, Options)
    Payload = Prepared.BytesValue
    Streams = SldprtArchive.from_bytes(Payload).streams
    Control = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Control, source_format="solidworks.sldprt").brep is not None
    if Change == "time":
        Later = PrepareCapsule(Source, BytesIO(), Epoch + 3600, Options)
        Streams["Header2"] = Later.StreamsValue["Header2"]
    elif Change == "cache":
        Streams[KGhostPartition] = b"extra"
    elif Change == "identity":
        Other = Replace(Source, metadata={"name": "CapsuleRenamed"})
        _, Archive = PrepareProfile(Other, Quick)
        Streams[KeywordsStream] = Archive.streams[KeywordsStream]
    elif Change == "order":
        Streams[KResolvedFeaturesStream] = Streams.pop(KResolvedFeaturesStream)
    else:
        assert Change in ("join", "collapsed")
        Geometry = Prepared.ProfileValue.GeometryValue
        assert isinstance(Geometry, CapsuleGraph)
        assert OffResolved(Prepared) == Streams[KResolvedFeaturesStream]
        Geometry.ArcValues[0].FieldsValue["fc8_s"] = 2 if Change == "collapsed" else 0
        Streams[KResolvedFeaturesStream] = OffResolved(Prepared)
    Changed = BuildSldprt(Streams, Template=Payload)
    assert Changed != Control
    return Changed
