from hashlib import sha256 as HashBytes
from struct import pack_into as PackInto, unpack_from as UnpackFrom

from pytest import mark as TestMark, raises as RaisesError

from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Resolved.RectanglePart import ReadRectPart
from tests.Convert.Api.ApiTestPaths import KRootPath

# the committed native rectangle supplies a real flagged leading row and owned relation handles
KSourcePath = KRootPath / (
    "re/automation/PairedCaptures/P03/solidworks-db1390476325/"
    "P03-solidworks-baseline-a.SLDPRT"
)


# contradictory saved selector rows must fail the full typed graph and retain public fallback status
@TestMark.parametrize("SlotValue", (0, 5))
def TestLineRoster(SlotValue: int) -> None:
    Original = KSourcePath.read_bytes()
    assert HashBytes(Original).hexdigest() == (
        "db1390476325f5817e6f80fb4067a3c6df5cc063315604c133ccbeaafdeac357"
    )
    Archive = SldprtArchive.from_bytes(Original)
    Model = NativePartModel(Archive, None)
    (SketchValue,) = Model.sketches
    assert SketchValue.rectangle is not None
    Geometry = SketchValue.rectangle.Profile.Geometry
    assert len(Geometry["lines"]) == 5
    assert Geometry["lines"][0]["native_id"] == -1
    Relation = Geometry["member_relations"][0]
    StreamName = "Contents/Config-0-ResolvedFeatures"
    Modified = bytearray(Archive.require(StreamName))
    Offset = Relation["end"] - 10
    assert UnpackFrom("<H2i", Modified, Offset) == Relation["line_handle_fields"]
    PackInto("<H", Modified, Offset, SlotValue)
    with RaisesError(ArchiveError, match="projected line|line slot"):
        _ = ReadRectPart(
            Archive.require("Contents/Config-0"),
            bytes(Modified),
            19000,
            HeaderData=Archive.get("Contents/Config-0-ModelHeader"),
        )
    Streams = dict(Archive.streams)
    Streams[StreamName] = bytes(Modified)
    Readback = NativePartModel(
        SldprtArchive.from_bytes(BuildSldprt(Streams, Template=Original)), None
    )
    assert all(Sketch.rectangle is None for Sketch in Readback.sketches)
