from collections.abc import Iterator

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField


# inline bodies are mandatory parts of a record while child objects are admitted separately
def ListBodyRefs(FieldsValue: tuple[NativeField, ...]) -> Iterator[str]:
    for FieldValue in FieldsValue:
        if FieldValue.KindValue in ("Base", "Embed"):
            yield FieldValue.TypeValue or FieldValue.NameValue
        yield from ListBodyRefs(FieldValue.BodyValue)
        yield from ListBodyRefs(FieldValue.OtherValue)
