from pytest import mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import KGhostPartition
from tests.Convert.Solidworks.RevolveSolids.MakeRevPayload import MakeRevPayload


# a valid revolve feature cannot authorize a solid when the rest of the generated document differs
@MarkTests.parametrize(("Plane", "Quick"), (("Right", False), ("Top", True)))
def TestRevStreams(Plane: str, Quick: bool) -> None:
    _, Payload = MakeRevPayload(Plane, Quick)
    Streams = SldprtArchive.from_bytes(Payload).streams
    Repacked = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Repacked, source_format="solidworks.sldprt").brep is not None
    for Stream in ("_MO_VERSION_19000/Biography", KGhostPartition):
        Changed = BuildSldprt(
            {**Streams, Stream: Streams.get(Stream, b"") + b"extra"}, Template=Payload
        )
        with ExpectError(SldprtFormatError):
            _ = OpenDocument(Changed, source_format="solidworks.sldprt")
        if Stream != KGhostPartition:
            with ExpectError(SldprtFormatError, match="no proven design"):
                _ = OpenDocument(
                    Changed, source_format="solidworks.sldprt", include_brep=False
                )
        Partial = OpenDocument(Changed, source_format="solidworks.sldprt", strict=False)
        assert Partial.brep is None and not Partial.brep_payloads
        assert Partial.metadata["solidworks_source_bytes"] == Changed
        (Solid,) = Partial.bodies
        assert Solid.topology.volume is None and Solid.topology.surface_area is None
        assert "solidworks.body_centroid_mm" not in Solid.attributes
