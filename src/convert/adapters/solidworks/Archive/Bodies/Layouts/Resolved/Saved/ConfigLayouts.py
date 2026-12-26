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
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedLayouts import (
    KResolvedLayouts,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedSchemas import (
    KResolvedSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedVirtuals import (
    KResolvedVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.ConfigFolderFields import (
    KConfigFolderFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Threads.ConfigThreadFields import (
    KThreadHolderFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedFaceFields import (
    KSavedFaceFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedLayouts import (
    KSavedAuxTypes,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SharedLayouts import (
    KSharedLayouts,
    KSharedSchemas,
    KSharedVirtuals,
)

# saved configurations can hold feature records so existing configuration rules keep precedence
KConfigLayouts = MappingProxyType(
    {
        **KResolvedLayouts,
        **KSharedLayouts,
        **KPartLayouts,
        **KSavedFaceFields,
        **KConfigFolderFields,
        **KThreadHolderFields,
        **KRelationFields,
    }
)

# configuration admission stops at the measured shared classes and excludes later feature families
KConfigSchemas = MappingProxyType(
    {
        **KResolvedSchemas,
        **KSharedSchemas,
        **KSavedAuxTypes,
        **KPartSchemas,
        **{NameValue: (1,) for NameValue in KRelationFields},
        "moCThreadInstRefEntHolder_c": (1,),
        "moCThreadRefEntHolder_c": (1,),
        "moCompFace_c": (1,),
        "moFtrFolder_c": (1,),
        "moMateReferenceGroupFolder_c": (1,),
        "moPosGroupFolder_c": (1,),
        "moSingleFaceRef_w": (1,),
    }
)

# reference folders in a configuration inherit the environment folder serializer slots
KConfigVirtuals = MappingProxyType(
    {
        **KResolvedVirtuals,
        **KSharedVirtuals,
        **KPartVirtuals,
        **{
            (ClassName, SlotValue): KPartVirtuals["moEnvFolder_c", SlotValue]
            for ClassName in (
                "moFtrFolder_c",
                "moMateReferenceGroupFolder_c",
                "moPosGroupFolder_c",
            )
            for SlotValue in (1000, 1016, 1208, 1216)
        },
    }
)
