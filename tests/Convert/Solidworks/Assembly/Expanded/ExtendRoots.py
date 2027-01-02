from copy import deepcopy as DeepCopy
from pathlib import Path as FilePath

from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KComponentTreeStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml


# appending references keeps the original mate strings and cached component paths independent of the display aliases
def ExtendRoots(Source: FilePath, Labels: tuple[str, str]) -> None:
    Payload = Source.read_bytes()
    Streams = SldprtArchive.from_bytes(Payload).streams
    TreeValue = XmlRoot(Streams[KComponentTreeStream])
    RootId = Elements(TreeValue, "swConfiguration")[0].attrib["swModelRef"]
    Models = Elements(TreeValue, "swModel")
    (Owner,) = (Entry for Entry in Models if Entry.get("id") == RootId)
    Branches = {
        Entry.attrib["id"] for Entry in Models if Elements(Entry, "swReference")
    }
    Children = Elements(Owner, "swReference")
    assert set(Labels).isdisjoint(Child.get("swName") for Child in Children)
    Original = next(Child for Child in Children if Child.get("swModelRef") in Branches)
    Highest = max(
        int(Value)
        for Entry in TreeValue.iter()
        for Value in (Entry.get("id", ""), Entry.get("swID", ""))
        if Value.isdecimal()
    )
    for Index, Label in enumerate(Labels):
        Added = DeepCopy(Original)
        Added.set("id", str(Highest + 2 * Index + 1))
        Added.set("swID", str(Highest + 2 * Index + 2))
        Added.set("swName", Label)
        Added.set("swReferenceNumber", "1")
        Owner.append(Added)
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    Updated = BuildSldprt(Streams, Template=Payload)
    assert SldprtArchive.from_bytes(Updated).streams == Streams
    _ = Source.write_bytes(Updated)
