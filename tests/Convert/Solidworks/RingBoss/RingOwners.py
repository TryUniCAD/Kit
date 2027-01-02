from pytest import approx as NearValue

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import ParseXml
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.geometry.Models.Sketch import Sketch
from tests.Convert.Solidworks.RingBoss.RingArcs import AssertArcOwners


# the first solid must depend on its actual supported sketch without consuming a previous body
def AssertRing(
    Archive: SldprtArchive, Expected: Sketch, Sizes: tuple[float, float, float]
) -> None:
    Linked = ReadNativeLink(Archive, 0, ReadSource=False)
    assert Linked.ResolvedValue.ReportValue["completed"]
    Roots = Linked.ResolvedValue.RootsValue
    assert len(Roots) == 19
    Front = RequireNative(Roots[13], "moRefPlane_c")
    Profile = RequireNative(Roots[-2], "moProfileFeature_c")
    Feature = RequireNative(Roots[-1], "moExtrusion_c")
    assert ReadNativeName(Front) == "Front Plane"
    assert ReadNativeName(Profile) == Expected.name
    assert ReadNativeName(Feature) == "RingBoss"
    Reference = RequireNative(Profile.FieldsValue["pd_f78"], "moCompRefPlane_c")
    assert NativeRecord(Reference.FieldsValue["ff0"])["f00"] == NativeNodeId(Front)
    assert ReadParents(Feature) == (Profile,)
    assert Feature.FieldsValue["f810"] == -1
    assert "f530" not in Feature.FieldsValue
    EndSpec = RequireNative(Feature.FieldsValue["f818"], "moEndSpec_c").FieldsValue
    assert (EndSpec["f08"], EndSpec["f0c"], EndSpec["f8c"], EndSpec["f128"]) == (
        1,
        0,
        0,
        1,
    )
    Driver = ReadDepthOwner(Linked, RequireNative(EndSpec["f18"]))
    assert Driver.DepthValue.name == "D1"
    assert Driver.DepthValue.native_value == Sizes[2] * 0.001
    SketchValue = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch")
    Owners = AssertArcOwners(SketchValue, Expected, (Sizes[0], Sizes[1]))
    assert Driver.Dimension.FieldsValue["f50"] not in Owners
    AssertRingKeys(Archive, NativeNodeId(Profile), NativeNodeId(Feature), Sizes)


# a coherent dimension edit must also reach the matching keyword owner in display units
def AssertRingKeys(
    Archive: SldprtArchive,
    SketchId: int,
    BossId: int,
    Sizes: tuple[float, float, float],
) -> None:
    Keywords = ParseXml(Archive.require(KeywordsStream))
    (Profile,) = Keywords.findall("Sketch")
    (Feature,) = Keywords.findall("Extrusion")
    assert Profile.attrib["id"] == str(SketchId)
    assert Feature.attrib["id"] == str(BossId)
    assert Profile.attrib["Name"] == "RingProfile"
    assert Feature.attrib["Name"] == "RingBoss"
    Outer, Inner = Profile.findall("Dimension")
    (Depth,) = Feature.findall("Dimension")
    Values = (Outer, Inner, Depth)
    assert tuple(ItemValue.attrib["Name"] for ItemValue in Values) == (
        "OuterRadius",
        "InnerRadius",
        "D1",
    )
    assert tuple(float(ItemValue.text or "") for ItemValue in Values) == NearValue(
        Sizes, rel=1e-14
    )
