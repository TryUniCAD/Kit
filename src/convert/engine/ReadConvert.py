from convert.adapters.base.AdapterProtocols import CadReaderAdapter
from convert.adapters.base.ContractTypes import KSourceType
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.registry import AdapterRegistry
from convert.engine.ProjectJsonRead import ProjectJsonRead
from interchange.document.Models.DocumentModel import CadDocument


# conversion needs complete json evidence before a requested geometry filter can affect admission
def ReadConvert(
    Registry: AdapterRegistry,
    SourceData: KSourceType,
    FormatId: str | None,
    Options: ReadOptions | None,
) -> tuple[CadDocument, CadReaderAdapter, frozenset[str]]:
    Settings = Options or ReadOptions()
    HasFilter = not (Settings.include_brep and Settings.include_tessellation)
    IntakeFlags = {"FullJson": True} if HasFilter else {}
    Document, Reader = Registry.ReadAdapter(
        SourceData, FormatId=FormatId, ReadOpts=Options, **IntakeFlags
    )
    if HasFilter and type(Reader) is JsonAdapter:
        Document, Roles = ProjectJsonRead(Document, Settings)
        return Document, Reader, Roles
    return Document, Reader, frozenset()
