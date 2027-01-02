from pathlib import Path as FilePath
from tempfile import TemporaryDirectory

from convert import open_document as OpenDocument
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Assembly.Expanded.ExtendRoots import ExtendRoots
from tests.Convert.Solidworks.Assembly.NestedInputs import KPinList, StageNested
from tests.Convert.Solidworks.Assembly.Placement.PlaceModules import PlaceModules


# removing the staged pair before the query rules out dependence on reloading either assembly
def MakeWorldDoc(TmpPath: FilePath) -> CadDocument:
    with TemporaryDirectory(dir=TmpPath) as Folder:
        Source = StageNested(FilePath(Folder), "original")
        ExtendRoots(Source, ("Probe", "Probe@Left"))
        LocalFrames = PlaceModules(Source)
        _ = PlaceModules(Source.with_name(KPinList[1][0]), LocalFrames)
        Document = OpenDocument(
            Source, include_brep=False, include_tessellation=False, strict=False
        )
    assert not Source.exists()
    assert Document.validate() == ()
    Assembly = Document.assembly
    assert Assembly is not None and len(Assembly.documents) == 1
    assert len(Assembly.instances) == 115 and len(Assembly.mates) == 124
    return Document
