from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.Part.PartLayouts import (
    KPartLayouts,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.Part.PartSchemas import (
    KPartSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.Part.PartVirtuals import (
    KPartVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Config.RelationFields import (
    KRelationFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedSchemas import (
    KResolvedSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedVirtuals import (
    KResolvedVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Written.WrittenLayouts import (
    KWrittenLayouts,
    KWrittenSchemas,
    KWrittenVirtuals,
)

# an equation pulls its sketch and dimension owners into the configuration stream
KWrittenConfig = MappingProxyType(
    {**KWrittenLayouts, **KPartLayouts, **KRelationFields}
)

# relation classes use the first schema in every observed saved equation
KConfigWriteSchemas = MappingProxyType(
    {
        **KResolvedSchemas,
        **KWrittenSchemas,
        **KPartSchemas,
        **{NameValue: (1,) for NameValue in KRelationFields},
    }
)

# configuration owners keep precedence over the resolved feature slots
KConfigWriteVirtuals = MappingProxyType(
    {**KResolvedVirtuals, **KWrittenVirtuals, **KPartVirtuals}
)
