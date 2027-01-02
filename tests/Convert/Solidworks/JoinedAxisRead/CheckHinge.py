from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.geometry.Models.Selection import Selection, SelectPathElem


# the reader must bind the ordered selections to native plane identities even when author ids differ
def CheckHinge(Document: CadDocument, Authored: CadDocument, Payload: bytes) -> None:
    Archive = SldprtArchive.from_bytes(Payload)
    Roots = ReadNativeLink(Archive, 0).ResolvedValue.RootsValue
    assert len(Roots) == 22
    Planes = {
        ReadNativeName(Owner): NativeNodeId(Owner)
        for Owner in Roots
        if Owner is not None and Owner.ClassValue.NameValue == "moRefPlane_c"
    }
    for Datum, Expected in zip(
        Document.support_planes, Authored.support_planes, strict=True
    ):
        assert Datum.name == Expected.name and Datum.transform == Expected.transform
        assert Datum.id == f"sldprt:plane:{Planes[Datum.name]}"
    _, Upper, Right = Document.support_planes
    First, Second = Document.selections
    for Selected, Target in ((First, Upper), (Second, Right)):
        assert Selected == Selection(
            Selected.id, Target.name, (SelectPathElem("support_plane", Target.id),)
        )
    Hinge = RequireNative(Roots[-1], "moRefAxis_c")
    Final = Document.feature_timeline[-1]
    assert Final.id == f"sldprt:feature:{NativeNodeId(Hinge)}"
    assert Final.name == ReadNativeName(Hinge) == Authored.feature_timeline[-1].name
    assert Final.kind == FeatureKind.KReference and Final.order == 2
    assert not Final.OutputBodyIds and not Final.parameter_ids
    assert Final.selection_ids == (First.id, Second.id)
    Original = Authored.feature_timeline[-1].definition
    assert isinstance(Original, PlaneAxis)
    assert Final.definition == PlaneAxis(
        First.id, Second.id, Original.StartMm, Original.EndMm
    )
