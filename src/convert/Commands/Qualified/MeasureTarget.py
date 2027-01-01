from pathlib import Path as FilePath

from convert.adapters.base.AdapterProtocols import CadWriterAdapter
from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter


# the portable sketch needs its native scaffold restored before ordinary writer selection can inspect it
def MeasureTarget(
    Target: KTargetType, DestFormat: str | None, Options: WriteOptions
) -> CadWriterAdapter | None:
    from convert.api.ApiContext import GetRegistry

    if KPartMeasureOpt not in Options.values:
        return None
    Registry = GetRegistry()
    if DestFormat:
        Writer = Registry.GetWriter(DestFormat)
    else:
        if not isinstance(Target, (str, FilePath)):
            return None
        Suffix = FilePath(Target).suffix.casefold()
        Matches = tuple(
            ItemValue
            for ItemValue in Registry.GetWriters()
            if Suffix
            in {Extension.casefold() for Extension in ItemValue.info.Extensions}
        )
        if len(Matches) != 1:
            return None
        Writer = Matches[0]
    return Writer if type(Writer) in (JsonAdapter, SldprtWriter) else None
