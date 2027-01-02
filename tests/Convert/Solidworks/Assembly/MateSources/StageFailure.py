from pathlib import Path as FilePath, PureWindowsPath

from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KComponentTreeStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml
from tests.Convert.Solidworks.Assembly.NestedInputs import KPinList


# an unavailable configuration must fail even when the child still matches every filename and occurrence
def StageFailure(Source: FilePath, Contrast: str) -> None:
    Child = Source.with_name(KPinList[1][0])
    if Contrast == "missing":
        Child.unlink()
        return
    if Contrast == "truncated":
        _ = Child.write_bytes(Child.read_bytes()[:7])
        return
    assert Contrast == "configuration"
    Payload = Source.read_bytes()
    Streams = SldprtArchive.from_bytes(Payload).streams
    TreeValue = XmlRoot(Streams[KComponentTreeStream])
    (FileId,) = (
        Entry.attrib["id"]
        for Entry in Elements(TreeValue, "swFile")
        if PureWindowsPath(Entry.attrib.get("swPath", "")).name.casefold()
        == Child.name.casefold()
    )
    (Nested,) = (
        Model
        for Model in Elements(TreeValue, "swModel")
        if Model.get("swFileRef") == FileId
    )
    Nested.set("swConfigurationName", "Absent child configuration")
    for Reference in Elements(TreeValue, "swReference"):
        if Reference.get("swModelRef") == Nested.attrib["id"]:
            Reference.set("swConfigurationName", Nested.attrib["swConfigurationName"])
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    _ = Source.write_bytes(BuildSldprt(Streams, Template=Payload))
