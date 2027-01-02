from copy import deepcopy as DeepCopy
from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KComponentTreeStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml
from interchange import Mesh as MeshValue
from tests.Convert.Solidworks.Assembly.MeshOwners.MeshCamInputs import (
    AddTwinsMut,
    PatchLabelMut,
)


# the original references must remain intact so the real mate paths still select the same parts
def AddBranchMut(
    TreeValue: Element,
    Owner: Element,
    Target: Element,
    Sibling: Element,
    Spelling: str,
    Caption: str,
) -> None:
    AddTwinsMut(TreeValue, Owner, (Target, Sibling), "A", "1")
    Parent, Mixed = Elements(Owner, "swReference")[-2:]
    Mixed.set("swName", Spelling)
    BranchId = int(Mixed.attrib["swID"]) + 1
    Parent.set("swModelRef", str(BranchId))
    Branch = Element(
        Owner.tag, {**Owner.attrib, "id": str(BranchId), "swName": Caption}
    )
    Child = DeepCopy(Target)
    Child.set("id", str(BranchId + 1))
    Child.set("swID", str(BranchId + 2))
    Child.set("swName", "B")
    Child.set("swReferenceNumber", "1")
    Branch.append(Child)
    TreeValue.append(Branch)


# only the second record changes so the first mesh independently verifies face boundaries
def MakeMixedPath(
    Payload: bytes, Second: MeshValue, Contrast: str, Historical: bool
) -> tuple[bytes, str]:
    Streams = SldprtArchive.from_bytes(Payload).streams
    TreeValue = XmlRoot(Streams[KComponentTreeStream])
    RootId = Elements(TreeValue, "swConfiguration")[0].attrib["swModelRef"]
    (Owner,) = (
        Model for Model in Elements(TreeValue, "swModel") if Model.get("id") == RootId
    )
    assert Second.provenance is not None
    TargetId = Second.provenance.native_id
    Children = Elements(Owner, "swReference")
    (Target,) = (Entry for Entry in Children if Entry.get("swModelRef") == TargetId)
    (Other,) = (Entry for Entry in Children if Entry.get("swModelRef") != TargetId)
    Prefix = "A-1@Old/B-1@"
    Length = len(str(Second.attributes["occurrence_path"]).encode("utf-16le")) // 2
    Caption = "R" * (Length - len(Prefix))
    assert Caption
    Owner.set("swName", "New" if Historical else "Old")
    Sibling = Target if Contrast == "same" else Other
    Spelling = "a-1@past/b" if Contrast == "distinct" else "a-1@old/b"
    if Contrast == "plain":
        Spelling += "-1"
    AddBranchMut(TreeValue, Owner, Target, Sibling, Spelling, Caption)
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    Changed = Prefix + Caption
    PatchLabelMut(Streams, Second, Changed)
    return BuildSldprt(Streams, Template=Payload), Changed
