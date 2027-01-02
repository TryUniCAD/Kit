from pytest import mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import KGhostPartition
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from tests.Convert.Solidworks.RevolveSolids.MakeRevPayload import MakeRevPayload


# a valid revolve feature cannot authorize a solid when the rest of the generated document differs
@MarkTests.parametrize(("Plane", "Quick"), (("Right", False), ("Top", True)))
def TestRevStreams(Plane: str, Quick: bool) -> None:
    Source, Payload = MakeRevPayload(Plane, Quick)
    Options = ReadOptions(include_brep=False, extract_raw_brep=True)
    Reader = SldprtAdapter()
    Design = Reader.read(Payload, Options)
    assert Design.brep is None and not Design.brep_payloads
    (Profile,) = Design.sketches
    (Support,) = (
        Datum for Datum in Design.support_planes if Datum.id == Profile.support_plane_id
    )
    assert Support.transform == Source.support_planes[0].transform
    assert (
        Design.feature_timeline
        == Reader.read(Payload, ReadOptions(include_brep=False)).feature_timeline
    )
    assert Options.extract_raw_brep
    Streams = SldprtArchive.from_bytes(Payload).streams
    Repacked = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Repacked, source_format="solidworks.sldprt").brep is not None
    for Stream in ("_MO_VERSION_19000/Biography", KGhostPartition):
        Changed = BuildSldprt(
            {**Streams, Stream: Streams.get(Stream, b"") + b"extra"}, Template=Payload
        )
        with ExpectError(SldprtFormatError):
            _ = OpenDocument(Changed, source_format="solidworks.sldprt")
        with ExpectError(SldprtFormatError, match="no proven design"):
            _ = OpenDocument(
                Changed, source_format="solidworks.sldprt", include_brep=False
            )
        with ExpectError(SldprtFormatError, match="no proven design"):
            _ = Reader.read(Changed, Options)
        Partial = OpenDocument(Changed, source_format="solidworks.sldprt", strict=False)
        assert Partial.brep is None and not Partial.brep_payloads
        assert Partial.metadata["solidworks_source_bytes"] == Changed
        (Solid,) = Partial.bodies
        assert Solid.topology.volume is None and Solid.topology.surface_area is None
        assert "solidworks.body_centroid_mm" not in Solid.attributes
