from convert.adapters.base.WritePolicy import GetFormatKey, GetFormatKeys
from convert.api.ApiContext import GetRegistry


# users need adapter discovery to distinguish available readers from supported output writers
def FormatReport(FormatName: str | None = None) -> list[dict[str, object]]:
    Registry = GetRegistry()
    Readers = {Adapter.info.FormatId: Adapter.info for Adapter in Registry.GetReaders()}
    Writers = {Adapter.info.FormatId: Adapter.info for Adapter in Registry.GetWriters()}
    FormatKey = GetFormatKey(FormatName) if FormatName is not None else None
    ReadIds, WriteIds = (
        {
            FormatId
            for FormatId, InfoData in Catalogue.items()
            if FormatKey is None or FormatKey in GetFormatKeys(InfoData)
        }
        for Catalogue in (Readers, Writers)
    )
    if FormatName is not None and not (ReadIds or WriteIds):
        raise ValueError(
            f"Unknown registered format {FormatName!r}; run kit formats to list identifiers and aliases"
        )
    return [
        {
            "format": FormatId,
            "name": (Readers.get(FormatId) or Writers[FormatId]).DisplayName,
            "extensions": (Readers.get(FormatId) or Writers[FormatId]).Extensions,
            "aliases": (Readers.get(FormatId) or Writers[FormatId]).AliasNames,
            "read": FormatId in ReadIds,
            "write": FormatId in WriteIds,
            **(
                {
                    "write_extensions": Writers[FormatId].Extensions,
                    "write_aliases": Writers[FormatId].AliasNames,
                }
                if FormatId in Writers
                and FormatId in Readers
                and (
                    Writers[FormatId].Extensions != Readers[FormatId].Extensions
                    or Writers[FormatId].AliasNames != Readers[FormatId].AliasNames
                )
                else {}
            ),
        }
        for FormatId in sorted(ReadIds | WriteIds)
    ]
