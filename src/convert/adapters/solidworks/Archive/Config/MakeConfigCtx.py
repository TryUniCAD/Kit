from convert.adapters.solidworks.Archive.Bodies.BodyContext import BodyContext
from convert.adapters.solidworks.Archive.Bodies.BodyUsage import BodyUsage
from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.Part.PartLayouts import (
    KPartLayouts,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.Part.PartSchemas import (
    KPartSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.Part.PartVirtuals import (
    KPartVirtuals,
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
        KConfigLayouts if ReadSource else KPartLayouts,
        KConfigVirtuals if ReadSource else KPartVirtuals,
        KConfigSchemas if ReadSource else KPartSchemas,
        Usage,
        DirectNodes=HeaderRefNodes(HeaderValue, VersionValue),
    )
