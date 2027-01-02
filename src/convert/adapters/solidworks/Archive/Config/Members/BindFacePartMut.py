from convert.adapters.solidworks.Archive.Bodies.BodyContext import BodyContext
from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# face wrappers in a configuration need the ordinary part context that feature streams already state
def BindFacePartMut(ContextValue: BodyContext, NodeValue: ArchiveNode) -> None:
    if NodeValue.ClassValue.NameValue != "moSingleFaceRef_w":
        return
    RootValue = ContextValue.PartRootValue
    if RootValue is None or RootValue.ClassValue.NameValue != "moPart_c":
        raise BodyUnsupported("configuration face reference requires an ordinary part")
    ContextValue.FlagsValue["model_is_part"] = 1
