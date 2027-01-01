from dataclasses import replace as ReplaceValue
from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KComponentTreeStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml
from tests.Convert.Solidworks.Properties.RunPartText import KPartCorpus, KProjectPath

# two existing component definitions let the public reader exercise independent and repeated selections
KAssemblySource = (
    KProjectPath
    / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024"
    / "ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS.SLDASM"
)

# the physical control has a single named configuration and one independently recorded body
KPartSource = KPartCorpus / "part-properties/CircularProperties.SLDPRT"


# the embedded variant exercises configuration switching without claiming a second native configuration
def PartContent(Embedded: bool) -> bytes:
    Source = KPartSource.read_bytes()
    assert (
        HashBytes(Source).hexdigest()
        == "1c1bc718661b88a119bc3ac041f97d56cf5b4a06e290e1ac1afc79d423e42d23"
    )
    if not Embedded:
        return Source
    Original = OpenDocument(
        Source, source_format="solidworks.sldprt", include_brep=False
    )
    (Active,) = Original.configurations
    Alternate = ReplaceValue(Active, id="alternative", name="Variant", active=False)
    Changed = ReplaceValue(Original, configurations=(Active, Alternate))
    Changed.assert_valid()
    return BuildSldprt({"Kit/Interchange": Changed.to_json().encode("utf-8")})


# the assembly graph retains its occurrence and mate ids while only the referenced files and names vary
def SelectParts(
    Folder: FilePath,
    Names: tuple[str, str],
    *,
    Copies: bool = False,
    Embedded: bool = False,
) -> FilePath:
    Source = KAssemblySource.read_bytes()
    assert (
        HashBytes(Source).hexdigest()
        == "1b3e01c99ecf948103ddbe1636581f8ad273224352496236263835ef1f929e81"
    )
    Streams = SldprtArchive.from_bytes(Source).streams
    TreeValue = XmlRoot(Streams[KComponentTreeStream])
    Files = {
        Entry.attrib["id"]: Entry
        for Entry in Elements(TreeValue, "swFile")
        if Entry.get("swDocType") == "PART"
    }
    Models = tuple(
        Entry
        for Entry in Elements(TreeValue, "swModel")
        if Entry.get("swFileRef") in Files
    )
    Payload = PartContent(Embedded)
    for Index, (Model, Choice) in enumerate(zip(Models, Names, strict=True)):
        FileName = "Other.SLDPRT" if Copies and Index else "Shared.SLDPRT"
        _ = (Folder / FileName).write_bytes(Payload)
        Files[Model.attrib["swFileRef"]].set("swPath", FileName)
        Model.set("swConfigurationName", Choice)
        for Child in Elements(TreeValue, "swReference"):
            if Child.get("swModelRef") == Model.attrib["id"]:
                Child.set("swConfigurationName", Choice)
    Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
    Target = Folder / "Selections.SLDASM"
    _ = Target.write_bytes(BuildSldprt(Streams, Template=Source))
    return Target
