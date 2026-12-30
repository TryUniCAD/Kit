from hashlib import sha256 as CalcSha
from io import BytesIO

from convert.adapters.base.WriteOptions import WriteOptions
from convert.api.ApiWrite import WriteDocument
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeader
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.Writing.Measured.ReadMeasInput import (
    ReadMeasInput,
)
from convert.Commands.Qualified.ProjectPartJson import ProjectPartJson
from interchange.document.Models.DocumentModel import CadDocument


# only a fully regenerated and measured source can surrender its retained archive during json export
def ExportPartJson(Document: CadDocument, Values: dict[str, object]) -> CadDocument:
    Original = Document.metadata.get(KSourceBytesKey)
    if (
        not IsColdRead(Document)
        or type(Original) is not bytes
        or CalcSha(Original).hexdigest() != Document.source.sha256
    ):
        raise ValueError("Measured part JSON requires a complete native part read")
    Epoch, _ = ReadMeasInput(WriteOptions(values=Values))
    Archive = SldprtArchive.from_bytes(Original, Document.source.path)
    if ContainerMo(Archive.streams) != KHeaderVersion:
        raise ValueError("Unsupported measured part header version")
    Header = ReadHeader(Archive.require("Header2"), KHeaderVersion)
    Locator = RequirePartPath(Header.SelfFile.PathValue, Epoch).PathName
    Stream = BytesIO()
    Result = WriteDocument(
        Document,
        Stream,
        DestFormat=KPartFormatId,
        ValidateData=True,
        AllowCarrier=False,
        InputValues={**Values, "final_destination": Locator},
    )
    if (
        not Result.vendor_loadable
        or not Result.application_usable
        or Stream.getvalue() != Original
    ):
        raise ValueError("Measured part JSON requires exact source regeneration")
    return ProjectPartJson(Document, Locator, Epoch)
