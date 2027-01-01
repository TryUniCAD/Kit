from pathlib import Path as FilePath

from convert.adapters.base.AdapterProtocols import CadWriterAdapter
from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.Commands.CheckPortable import CheckPortable
from convert.Commands.Qualified.ExportPartJson import ExportPartJson
from convert.Commands.Qualified.RestorePart import RestorePart
from interchange.document.Models.DocumentModel import CadDocument


# typed writes and file conversion must prove the same measured source before staging any output
def ProjectMeasured(
    Document: CadDocument,
    Target: KTargetType,
    Writer: CadWriterAdapter,
    Options: WriteOptions,
) -> CadDocument:
    from convert.api.ApiContext import GetRegistry

    if Options.validate is not True:
        raise ValueError("Measured part interchange requires validation")
    Document.assert_valid()
    Values = dict(Options.values)
    if type(Writer) is JsonAdapter:
        if type(GetRegistry().GetWriter(KPartFormatId)) is not SldprtWriter:
            raise ValueError(
                "Measured JSON export requires the registered SOLIDWORKS part adapters"
            )
        Projected = ExportPartJson(Document, Values, Options.configuration)
        CheckPortable(Projected, WriterQualifiedPart=True)
        return Projected
    if type(Writer) is not SldprtWriter:
        raise ValueError("Measured part restoration requires the native part writer")
    CheckPortable(Document, WriterQualifiedPart=True)
    Locator = (
        str(FilePath(Target).expanduser().resolve())
        if isinstance(Target, (str, FilePath))
        else Values.get("final_destination")
    )
    if not isinstance(Locator, (str, FilePath)):
        raise ValueError("Measured part streams require a final destination")
    return RestorePart(Document, str(Locator), Values)
