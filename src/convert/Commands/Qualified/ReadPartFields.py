from collections.abc import Iterable


# contradictory values must be refused before the json decoder can discard an earlier field
def ReadPartFields(Pairs: Iterable[tuple[str, object]]) -> dict[str, object]:
    Fields: dict[str, object] = {}
    for FieldName, Value in Pairs:
        if FieldName in Fields:
            raise ValueError("Repeated SOLIDWORKS JSON field")
        Fields[FieldName] = Value
    return Fields
