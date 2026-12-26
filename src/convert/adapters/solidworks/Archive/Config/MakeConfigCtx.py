from convert.adapters.solidworks.Archive.Bodies.BodyContext import BodyContext
from convert.adapters.solidworks.Archive.Bodies.BodyUsage import BodyUsage
from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.WrittenConfig import (
    KConfigWriteSchemas,
    KConfigWriteVirtuals,
    KWrittenConfig,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.ConfigLayouts import (
    KConfigLayouts,
    KConfigSchemas,
    KConfigVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.NewBodyUsage import NewBodyUsage
from convert.adapters.solidworks.Archive.Header.HeaderRefNodes import HeaderRefNodes
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# one ordinary part graph uses the original model header identities and explicit part owners
def MakeConfigCtx(
    VersionValue: int,
    HeaderValue: ArchiveNode,
    UsageValue: BodyUsage | None,
    *,
    ReadSource: bool = False,
) -> BodyContext:
    Usage = NewBodyUsage(VersionValue, UsageValue)
    return BodyContext(
        VersionValue,
        KConfigLayouts if ReadSource else KWrittenConfig,
        KConfigVirtuals if ReadSource else KConfigWriteVirtuals,
        KConfigSchemas if ReadSource else KConfigWriteSchemas,
        Usage,
        FlagsValue={"model_is_part": 1},
        DirectNodes=HeaderRefNodes(HeaderValue, VersionValue),
    )
