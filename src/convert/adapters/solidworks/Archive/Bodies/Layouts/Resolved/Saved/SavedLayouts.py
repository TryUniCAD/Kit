from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.HoleSchemas import (
    KHoleSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.HoleVirtuals import (
    KHoleVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedFaceFields import (
    KSavedFaceFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedHoleFields import (
    KSavedHoleFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SharedLayouts import (
    KSharedLayouts,
    KSharedSchemas,
    KSharedVirtuals,
)

# cached notes and historical marks retain a distinct saved owner
KSavedAuxTypes = MappingProxyType(
    {"moFtrFolder_c": (1,), "moNotesAreaFtrFolder_c": (1,), "moPMarkRecord_c": (1,)}
)

# saved archives admit the linked records required for their feature graph
KSavedLayouts = MappingProxyType(
    {
        **KSharedLayouts,
        **KSavedFaceFields,
        **KSavedHoleFields,
    }
)

# feature classes join the shared schemas only on the saved source path
KSavedSchemas = MappingProxyType(
    {
        **KSharedSchemas,
        **KHoleSchemas,
    }
)

# saved feature dispatch extends the shared slots without changing cold owners
KSavedVirtuals = MappingProxyType(
    {
        **KSharedVirtuals,
        **KHoleVirtuals,
    }
)
