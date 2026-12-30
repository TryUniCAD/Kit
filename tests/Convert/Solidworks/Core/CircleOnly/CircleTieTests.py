from struct import pack as PackValue

from pytest import mark as TestMark

from convert.adapters.solidworks.Config.RootLayout import KConfigGen
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Resolved.Circular.ReadCircleOnly import ReadCircleOnly
from convert.api.ApiOpen import OpenDocument
from tests.Convert.Solidworks.Core.CircleOnly.CirclePrecisionTests import (
    KPrecisionCohort,
)


# the test archive retains typed geometry and scalar ownership on both sides of the display decision
def BuildCircleTie(DisplayText: bytes) -> bytes:
    Source = (KPrecisionCohort / "HeldoutCircle.SLDPRT").read_bytes()
    Stream = "Contents/Config-0-ResolvedFeatures"
    Keywords = "swXmlContents/KeyWords"
    Streams = SldprtArchive.from_bytes(Source).streams
    DataValue = Streams[Stream]
    Profile = ReadCircleOnly(Streams["Contents/Config-0"], DataValue, KConfigGen)
    SeamPoint = Profile.Points[Profile.Circle["seam_slot"]]["xy_m"]
    Metres = Profile.Diameter["diameter_m"]
    Target = 0.038085
    for Before, After in (
        (Metres, Target),
        *((Value, Value * Target / Metres) for Value in SeamPoint),
    ):
        Original = PackValue("<d", Before)
        assert Original in DataValue
        DataValue = DataValue.replace(Original, PackValue("<d", After))
    Streams[Stream] = DataValue
    assert Streams[Keywords].count(b"138.57") == 1
    Streams[Keywords] = Streams[Keywords].replace(b"138.57", DisplayText)
    return BuildSldprt(Streams, Template=Source)


# the public reader accepts the observed rounding direction and refuses the other midpoint label
@TestMark.parametrize(
    ("DisplayText", "Accepted"), ((b"38.09", True), (b"38.08", False))
)
def CheckCircleTie(DisplayText: bytes, Accepted: bool) -> None:
    Document = OpenDocument(
        BuildCircleTie(DisplayText),
        SourceFormat=KPartFormatId,
        IncludeBrep=False,
        IncludeTess=False,
        StrictMode=True,
    )
    (Diameter,) = Document.parameters
    (SketchValue,) = Document.sketches
    if Accepted:
        assert len(Document.bodies) == 0
        assert Diameter.value.value == 38.085
        assert Diameter.attributes["native_role"] == "driving"
        assert "native_profile_state" in SketchValue.attributes
        assert "Lights and Cameras" in {
            Value.name for Value in Document.feature_timeline
        }
    else:
        assert Diameter.value.value == 38.08
        assert Diameter.attributes["native_role"] == "unresolved"
        assert "native_profile_state" not in SketchValue.attributes
