from copy import deepcopy as DeepCopy
from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath, PureWindowsPath

from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KComponentTreeStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml

# the original parent and child were independently inventoried with their exact mate counts
KFolder = (
    FilePath(__file__).resolve().parents[4]
    / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024"
)

# each input is verified before modifying its component tree in a private folder
KPinList = (
    (
        "ENSAMBLE 3_IZQUIERDO.SLDASM",
        "52bbdca5c11fd567987cd02891e839aab840383d1e7506926a48c7afd591b0bc",
    ),
    (
        "ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS.SLDASM",
        "1b3e01c99ecf948103ddbe1636581f8ad273224352496236263835ef1f929e81",
    ),
)

# distinct directories preserve the identities of two real parts after their filenames are made equal
KParts = (
    "SOPORTE DE ARBOL DE LEVAS.SLDPRT",
    "CUBIERTA DE SOPORTE DE ARBOL DE LEVAS.SLDPRT",
)


# retain the native mate streams and vary only the component paths and requested reference contrast
def RepackModels(Payload: bytes, Contrast: str) -> bytes:
    Streams = SldprtArchive.from_bytes(Payload).streams
    TreeValue = XmlRoot(Streams[KComponentTreeStream])
    Files: set[str] = set()
    for Entry in Elements(TreeValue, "swFile"):
        Label = PureWindowsPath(Entry.attrib.get("swPath", "")).name.upper()
        if Label in KParts:
            Entry.set("swPath", rf"C:\Block{KParts.index(Label)}\Shared.SLDPRT")
            Files.add(Entry.attrib["id"])
    Models = [
        Model
        for Model in Elements(TreeValue, "swModel")
        if Model.get("swFileRef") in Files
    ]
    assert len(Models) == 2
    Selected = "shared" if Contrast == "case" else "Shared"
    for Model in Models:
        Model.set("swConfigurationName", Selected)
    ModelIds = {Model.attrib["id"] for Model in Models}
    References = [
        Child
        for Child in Elements(TreeValue, "swReference")
        if Child.get("swModelRef") in ModelIds
    ]
    for Child in References:
        Child.set("swConfigurationName", Selected)
    if Contrast == "conflict":
        References[0].set("swID", "2147483647")
    if Contrast == "ambiguous":
        Unplaced = DeepCopy(Models[0])
        Unplaced.set("id", "2147483647")
        TreeValue.append(Unplaced)
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    return BuildSldprt(Streams, Template=Payload)


# sibling discovery depends on the real parent and child names even with part resolution deferred
def StageNested(Folder: FilePath, Contrast: str) -> FilePath:
    for Index, (Filename, Digest) in enumerate(KPinList):
        Payload = (KFolder / Filename).read_bytes()
        assert HashBytes(Payload).hexdigest() == Digest
        if Contrast != "original":
            Payload = RepackModels(Payload, Contrast if Index else "shared")
        _ = (Folder / Filename).write_bytes(Payload)
    return Folder / KPinList[0][0]
