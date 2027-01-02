from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Bodies.FieldScope import FieldScope
from convert.adapters.solidworks.Archive.Bodies.ReadScopeValue import ReadScopeValue
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# projection targets depend on whether an earlier optional object array holds any member
def HasItems(ScopeValue: FieldScope, FieldName: str) -> bool:
    ArrayValue = ReadScopeValue(ScopeValue, FieldName)
    if ArrayValue is None:
        return False
    if (
        not isinstance(ArrayValue, ArchiveNode)
        or ArrayValue.ClassValue.NameValue != "suObArray"
    ):
        raise BodyUnsupported("native item branch requires an object array")
    CountValue = ArrayValue.FieldsValue["n"]
    return isinstance(CountValue, int) and CountValue > 0
