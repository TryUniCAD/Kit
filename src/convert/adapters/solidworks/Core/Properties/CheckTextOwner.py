from struct import error as StructError

from convert.adapters.solidworks.Container.Format import KResolvedFeaturesStream
from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Config.Link.ReadModelHead import ReadModelHead
from convert.adapters.solidworks.Archive.Config.ReadPartConfig import ReadPartConfig
from convert.adapters.solidworks.Archive.Header.ReadFileTable import GetFileRef
from convert.adapters.solidworks.Archive.Properties.ReadPropManager import (
    ReadPropManager,
)
from convert.adapters.solidworks.Config.CutConfig import ReadCutConfig
from convert.adapters.solidworks.Config.RootLayout import KConfigGen
from convert.adapters.solidworks.Container.Archive import ArchiveError, ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Properties.ReadCoreProps import ReadCoreProps
from convert.adapters.solidworks.Core.Properties.ReadCustomProps import ReadCustomProps
from convert.adapters.solidworks.Core.Properties.ReadPropOwners import CheckPropConfig
from convert.adapters.solidworks.Resolved.Cut.CutLinks import ReadCutLinks
from convert.adapters.solidworks.Resolved.Cut.CutProof import ReadCutProof
from interchange.document.Models.DocumentModel import CadDocument


# an empty sidecar on an equation driven cut requires both complete archive lanes and the original saved header
def CheckTextOwner(
    Document: CadDocument, Archive: SldprtArchive, Fields: dict[int, dict[str, str]]
) -> None:
    try:
        Graph = ReadPartConfig(Archive)
    except BodyUnsupported as Failure:
        if (
            Fields != {0: {}}
            or Archive.format_version != 4
            or ContainerMo(Archive.streams) != KConfigGen
        ):
            raise
        CheckCutOwner(Document, Archive, Failure)
        return
    if Fields:
        CheckPropConfig(Document, Graph)


# the typed centering equations establish the configuration owner only for empty file and cut list managers
def CheckCutOwner(
    Document: CadDocument, Archive: SldprtArchive, Failure: BodyUnsupported
) -> None:
    try:
        if (
            ReadPropManager(Archive.require("Contents/CusProps"), KConfigGen)
            != "empty_key_zero_file_and_cut_list"
            or ReadCoreProps(Archive.require("docProps/core.xml"))
            or ReadCustomProps(Archive.require("docProps/custom.xml"), False)
        ):
            raise Failure
        Header = ReadModelHead(Archive, KConfigGen)
        if (
            GetFileRef(Header.FieldsValue.get("f38")).ConfigValue
            != Document.configurations[0].name
        ):
            raise Failure
        Config = ReadCutConfig(Archive.require("Contents/Config-0"), KConfigGen)
        Links = ReadCutLinks(Archive.require(KResolvedFeaturesStream), Config)
        _ = ReadCutProof(Links, Config)
    except (ArchiveError, StructError):
        raise Failure from None
