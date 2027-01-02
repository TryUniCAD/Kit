from math import isclose as IsClose

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import ParseKeywords
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import PocketCase
from tests.Convert.Solidworks.SharedOffset.CheckPlaneLink import CheckPlaneLink


# the full circle must have a distinct centre and a shared seam even without a radial dimension
def CheckToolShape(Profile: ArchiveNode, Model: PocketCase) -> None:
    Sketch = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch").FieldsValue
    assert (Sketch["narcs"], Sketch["npoints"], Sketch["nlines"]) == (1, 2, 0)
    (Entry,) = NativeRows(Sketch["arcs"])
    Curve = NativeRecord(Entry["arc"])
    assert (Curve["fdc_s"], Curve["fc8_s"], Curve["fcc_s"]) == (0, 1, 1)
    Center, Marker = (
        NativeRecord(NativeRecord(Record["point"])["pos"])
        for Record in NativeRows(Sketch["points"])
    )
    Right, Upper = (Value * 0.001 for Value in Model.Center)
    assert (Center["x"], Center["y"]) == (Right, Upper)
    assert (Marker["x"], Marker["y"]) == (Right + Model.Radius * 0.001, Upper)
    Sizes = NativeRecord(Sketch["dims"])
    if Model.RadialMode is None:
        assert not Sizes.get("log_g1") and not Sizes.get("val_g1")
        return
    (Fixed,) = NativeRows(Sizes["log_g1"])
    (Driver,) = NativeRows(Sizes["val_g1"])
    Anchor = NativeRecord(Fixed["d"])
    assert Anchor["f80"] == 17 and RequireNative(Anchor["h1"]).FieldsValue["idx"] == 0
    Radial = RequireNative(Driver["d"], "sgCircleDim")
    Diameter = Model.RadialMode == "diameter"
    assert Radial.FieldsValue["f80"] == (15 if Diameter else 3)
    Scalar = RequireNative(Radial.FieldsValue["f28"], "moLengthParameter_c")
    assert Scalar.FieldsValue["f58"] == Model.Radius * 0.001 * (2 if Diameter else 1)


# keyword rows must follow actual feature identities and expose only the authored drives in millimetres
def CheckToolKeys(
    Archive: SldprtArchive,
    Roots: tuple[ArchiveNode, ...],
    Model: PocketCase,
    Depth: float,
) -> None:
    _, Features = ParseKeywords(Archive.require(KeywordsStream))
    Items = Features[-4:]
    assert [Entry.xml_tag for Entry in Items] == [
        "Sketch",
        "Extrusion",
        "Sketch",
        "Extrusion",
    ]
    assert "Type" not in Items[-1].properties
    assert Items[-1].properties["DissectableChildren"] == str(Items[-2].object_id)
    Radius = Model.Radius * (2 if Model.RadialMode == "diameter" else 1)
    Lengths = (None, Model.StockDepth, Radius if Model.RadialMode else None, Depth)
    for Entry, Owner, Length in zip(Items, Roots, Lengths, strict=True):
        assert Entry.object_id == NativeNodeId(Owner)
        assert Entry.name == ReadNativeName(Owner)
        if Length is None:
            assert not Entry.dimensions
        else:
            (Driver,) = Entry.dimensions
            assert Driver.name == "D1" and Driver.value_mm is not None
            assert IsClose(Driver.value_mm, Length, rel_tol=1e-14)


# a blind cut uses the inward direction bit and must retain an unselected single body scope
def CheckCutEnd(Cutter: ArchiveNode) -> ArchiveNode:
    Fields = Cutter.FieldsValue
    assert Cutter.ClassValue.NameValue == "moICE_c" and Fields["f810"] == 1
    assert FieldInt(Fields, "f28") & 0x201CA == 0x201CA
    assert all(
        Fields[Field] == 0
        for Field in ("f544", "has_f528", "has_f530", "has_f548", "has_f4c0")
    )
    assert Fields["f538"] is None
    Limit = RequireNative(Fields["f818"], "moEndSpec_c").FieldsValue
    assert (Limit["f08"], Limit["f0c"], Limit["f8c"]) == (1, 0, 1)
    assert all(Limit[Field] is None for Field in ("f20", "fc8", "fd0"))
    assert RequireNative(Limit["f140"], "moFromEndSpec_c").FieldsValue["t"] == 0
    return RequireNative(Limit["f18"], "moDisplayDistanceDim_c")


# independent decoding must recover the ordered profiles and separate live depths from the compressed archive
def VerifyPocket(Archive: SldprtArchive, Model: PocketCase, Depth: float) -> None:
    Linked = ReadNativeLink(Archive, 0, ReadSource=True)
    Features = IndexFeatures(Linked)
    Nodes = tuple(Features.values())
    Roots = Nodes[-4:]
    Outline, Stock, Profile, Cutter = Roots
    assert [ReadNativeName(Owner) for Owner in Roots] == [
        "BossProfile",
        "BaseBoss",
        "PocketCircle",
        "BlindPocket",
    ]
    (Front,) = (
        Owner for Owner in Nodes[-8:-5] if ReadNativeName(Owner) == "Front Plane"
    )
    for Drawing in (Outline, Profile):
        assert Drawing.ClassValue.NameValue == "moProfileFeature_c"
        CheckPlaneLink(
            Drawing.FieldsValue["pd_f78"], Linked.ConfigValue.RootValue, Front, 3
        )
    Producer = ReadExtrude(Linked, Stock, Features)
    assert Producer.ProfileValue is Outline and not Producer.IsReversed
    assert Stock.FieldsValue["f810"] == -1
    (Parent,) = ReadParents(Cutter)
    assert Parent is Profile
    ToolSize = ReadDepthOwner(Linked, CheckCutEnd(Cutter))
    StockSize = Producer.DepthValue
    assert (
        StockSize.Dimension.FieldsValue["f50"] != ToolSize.Dimension.FieldsValue["f50"]
    )
    for Driver, Expected in ((StockSize, Model.StockDepth), (ToolSize, Depth)):
        assert Driver.DepthValue.name == "D1"
        assert Driver.DepthValue.native_value == Expected * 0.001
    CheckToolShape(Profile, Model)
    CheckToolKeys(Archive, Roots, Model, Depth)
