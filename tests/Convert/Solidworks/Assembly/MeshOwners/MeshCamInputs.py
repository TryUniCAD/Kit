from copy import deepcopy as DeepCopy
from hashlib import sha256 as HashBytes
from xml.etree.ElementTree import Element

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KComponentTreeStream,
    KDisplayListsStream,
)
from convert.adapters.solidworks.Core.Native import EncodeNativeXml
from interchange import CadDocument, Mesh as MeshValue
from tests.Convert.Solidworks.Assembly.NestedInputs import KFolder, KPinList


# reading only the pinned child bytes isolates cache evidence from sibling files on disk
def ReadCamSource() -> tuple[bytes, CadDocument]:
    Filename, Digest = KPinList[1]
    Payload = (KFolder / Filename).read_bytes()
    assert HashBytes(Payload).hexdigest() == Digest
    Document = OpenDocument(
        Payload, source_format="solidworks.sldasm", include_brep=False
    )
    Assembly = Document.assembly
    assert Assembly is not None and not Assembly.documents
    assert len(Assembly.instances) == len(Document.meshes) == 2
    assert len(Assembly.mates) == 3 and len(Assembly.mate_entities) == 6
    return Payload, Document


# a separate reference number keeps both original mate targets unambiguous in either insertion order
def AddOwnersMut(TreeValue: Element, First: MeshValue, Order: str, Direct: bool) -> str:
    RootId = Elements(TreeValue, "swConfiguration")[0].attrib["swModelRef"]
    (Owner,) = (
        Model for Model in Elements(TreeValue, "swModel") if Model.get("id") == RootId
    )
    assert First.provenance is not None
    TargetId = First.provenance.native_id
    Children = Elements(Owner, "swReference")
    (Original,) = (Entry for Entry in Children if Entry.get("swModelRef") == TargetId)
    (Other,) = (Entry for Entry in Children if Entry.get("swModelRef") != TargetId)
    Label = Original.attrib["swName"]
    Number = Original.get("swReferenceNumber", "1")
    Previous = First.attributes["occurrence_path"]
    assert isinstance(Previous, str)
    Segment, Parent = Previous.split("@")
    assert Segment.casefold() == f"{Label}-{Number}".casefold()
    assert Parent.casefold() != Owner.attrib["swName"].casefold()
    if Direct:
        Owner.set("swName", Parent)
    NextNumber = Number[:-1] + ("8" if Number.endswith("9") else "9")
    Sources = {
        "same": (Original, Original),
        "first": (Original, Other),
        "last": (Other, Original),
    }
    AddTwinsMut(TreeValue, Owner, Sources[Order], Label, NextNumber)
    return Previous.replace(f"-{Number}@", f"-{NextNumber}@", 1)


# each copy retains its source definition and configuration while acquiring distinct object and feature ids
def AddTwinsMut(
    TreeValue: Element,
    Owner: Element,
    Sources: tuple[Element, Element],
    Label: str,
    Number: str,
) -> None:
    Highest = max(
        int(Value)
        for Entry in TreeValue.iter()
        for Value in (Entry.get("id", ""), Entry.get("swID", ""))
        if Value.isdecimal()
    )
    for Index, Source in enumerate(Sources):
        Added = DeepCopy(Source)
        Added.set("id", str(Highest + 2 * Index + 1))
        Added.set("swID", str(Highest + 2 * Index + 2))
        Added.set("swName", Label)
        Added.set("swReferenceNumber", Number)
        Owner.append(Added)


# equal length substitutions keep the preceding mesh boundary and every face offset independently comparable
def PatchLabelMut(Streams: dict[str, bytes], MeshData: MeshValue, Changed: str) -> None:
    assert MeshData.provenance is not None
    (Record,) = MeshData.provenance.spans
    assert Record.stream == KDisplayListsStream
    Display = Streams[Record.stream]
    Start = Record.offset
    Finish = Start + Record.length
    Before = str(MeshData.attributes["occurrence_path"]).encode("utf-16le")
    After = Changed.encode("utf-16le")
    Section = Display[Start:Finish]
    assert Section.count(Before) == 1 and len(Before) == len(After) and Before != After
    Streams[Record.stream] = (
        Display[:Start] + Section.replace(Before, After) + Display[Finish:]
    )


# changing one digit in the first cached path preserves all face data and every later record offset
def MakeMeshPair(
    Payload: bytes, First: MeshValue, Order: str, Direct: bool
) -> tuple[bytes, str]:
    Streams = SldprtArchive.from_bytes(Payload).streams
    TreeValue = XmlRoot(Streams[KComponentTreeStream])
    Changed = AddOwnersMut(TreeValue, First, Order, Direct)
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    PatchLabelMut(Streams, First, Changed)
    return BuildSldprt(Streams, Template=Payload), Changed


# a separator in the second label exposes any triangles assigned to the preceding record by mistake
def MakeSlashPair(
    Payload: bytes,
    Second: MeshValue,
    Contrast: str,
    Historical: bool = False,
    Local: str = "A/B",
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
    Length = len(str(Second.attributes["occurrence_path"]).encode("utf-16le")) // 2
    Caption = "R" * (Length - len(f"{Local}-1@"))
    assert Caption
    Owner.set("swName", Caption)
    Sibling = Target if Contrast == "same" else Other
    AddTwinsMut(TreeValue, Owner, (Target, Sibling), Local, "1")
    Latest = Elements(Owner, "swReference")[-1]
    if Contrast in ("unique", "renamed"):
        Owner.remove(Latest)
        if Contrast == "renamed":
            Elements(Owner, "swReference")[-1].set("swName", "C@D")
    elif Contrast == "alias":
        Latest.set("swName", f"{Local.lower()}-1")
    DisplayName = "X" * len(Caption) if Historical else Caption
    Changed = f"{Local}-1@{DisplayName}"
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    PatchLabelMut(Streams, Second, Changed)
    return BuildSldprt(Streams, Template=Payload), Changed
