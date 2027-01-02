from pathlib import Path as FilePath

from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KComponentTreeStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml


# both files must describe the same child placements even if their component tables have different local identifiers
def PlaceModules(
    Source: FilePath, LocalFrames: dict[str, str] | None = None
) -> dict[str, str]:
    Payload = Source.read_bytes()
    Streams = SldprtArchive.from_bytes(Payload).streams
    TreeValue = XmlRoot(Streams[KComponentTreeStream])
    Models = {Model.attrib["id"]: Model for Model in Elements(TreeValue, "swModel")}
    RootId = Elements(TreeValue, "swConfiguration")[0].attrib["swModelRef"]
    Children = Elements(Models[RootId], "swReference")
    if LocalFrames is None:
        for Entry in Children:
            Entry.set("swTransform", "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
        First, Second = Children[-2:]
        assert First.attrib["swModelRef"] == Second.attrib["swModelRef"]
        First.set("swTransform", "0 0 1 0 0 1 0 0 -1 0 0 0 0.1 0.2 0.3 1")
        Second.set("swTransform", "0 1 0 0 -1 0 0 0 0 0 1 0 -0.05 0.025 0.06 1")
        Children = Elements(Models[First.attrib["swModelRef"]], "swReference")
        Plate, Gauge = Children
        LocalFrames = {
            Plate.attrib["swID"]: "1 0 0 0 0 0 1 0 0 -1 0 0 0.01 0.02 0.03 1",
            Gauge.attrib["swID"]: "0 -1 0 0 1 0 0 0 0 0 1 0 -0.004 0.007 0.009 1",
        }
    assert len(Children) == len(LocalFrames) == 2
    for Entry in Children:
        Entry.set("swTransform", LocalFrames[Entry.attrib["swID"]])
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    _ = Source.write_bytes(BuildSldprt(Streams, Template=Payload))
    return LocalFrames
