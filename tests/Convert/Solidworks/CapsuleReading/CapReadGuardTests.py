from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests, raises as ExpectError

from convert import (
    extract_brep as ExtractBrep,
    open_document as OpenDocument,
    write_document as WriteDocument,
)
from convert.adapters.registry.RegistryErrors import NotFoundError
from convert.adapters.solidworks.Container.Container import SldprtFormatError
from tests.Convert.Solidworks.CapsuleReading.CapReadOptions import CapReadOptions
from tests.Convert.Solidworks.CapsuleReading.DamageCapsule import DamageCapsule
from tests.Convert.Solidworks.CapsuleWriting.CapsulePrepTests import PrepareProfile
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import MakeCapsuleDoc


# disabling boundary construction must never allow conflicting source records to qualify as an editable capsule
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize(
    "Change", ("time", "identity", "order", "join", "collapsed", "cache")
)
def TestCapDamage(Change: str, Quick: bool) -> None:
    Changed = DamageCapsule(Change, Quick)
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


# a reconstructed boundary supplies neither a raw kernel payload nor permission to publish a capsule
def TestCapLimits(TmpPath: FilePath) -> None:
    Source = MakeCapsuleDoc("Front")
    Payload, _ = PrepareProfile(Source, False)
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    assert Document.brep is not None
    with ExpectError(SldprtFormatError, match="no readable Parasolid payload"):
        _ = ExtractBrep(Payload, TmpPath, source_format="solidworks.sldprt")
    assert not tuple(TmpPath.iterdir())
    Output = BytesIO(b"untouched")
    with ExpectError(NotFoundError, match="does not support the destination"):
        _ = WriteDocument(
            Document,
            Output,
            destination_format="solidworks.sldprt",
            allow_carrier=False,
            values=CapReadOptions(Source, False).values,
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0
