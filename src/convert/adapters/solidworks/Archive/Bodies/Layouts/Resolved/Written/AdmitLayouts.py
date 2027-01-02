from collections.abc import Mapping
from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Written.ListBodyRefs import (
    ListBodyRefs,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField


# the encoder reuses the exact reader rows so one proven definition owns both directions
def AdmitLayouts(
    ClassNames: tuple[str, ...],
    ReaderRows: Mapping[str, tuple[NativeField, ...]],
    WriterRows: Mapping[str, tuple[NativeField, ...]],
) -> Mapping[str, tuple[NativeField, ...]]:
    Pending = list(ClassNames)
    Admitted: dict[str, tuple[NativeField, ...]] = {}
    while Pending:
        NameValue = Pending.pop()
        if NameValue in Admitted or NameValue in WriterRows:
            continue
        if NameValue not in ReaderRows:
            raise ValueError(f"reader has no proven field definition for {NameValue}")
        Admitted[NameValue] = ReaderRows[NameValue]
        Pending.extend(ListBodyRefs(ReaderRows[NameValue]))
    return MappingProxyType(Admitted)
