from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)


# an integer driver must identify the same dimension in both the editable record and the binary geometry
def ReadSlotNum(
    ValueInput: float, NameValue: str, LowerLimit: float | None = None
) -> float:
    Numeric = ReadStyleNum(ValueInput, NameValue, LowerLimit)
    if ValueInput != Numeric:
        raise ValueError(f"{NameValue} loses precision in slot geometry")
    return Numeric
