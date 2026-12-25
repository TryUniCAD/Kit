from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedHoleFields import (
    KSavedHoleFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# faces made by later features name their source entity beside the shared identity record
KSurfaceIdFields = MappingProxyType(
    {
        "moCompSurfaceBody_c": KSavedHoleFields["moCompSolidBody_c"],
        "moDerivedSurfIdRep_c": (
            NativeField("Base", "er.FUN_4bba8790"),
            NativeField("Embed", "f38", "moEntityId_c"),
            NativeField("Scalar", "f48", "i32"),
        ),
        "moDraftSurfIdRep_c": (NativeField("Base", "er.FUN_4bbaa6a0"),),
        "moFilletSurfIdRep_c": (NativeField("Base", "er.FUN_4bbaa6a0"),),
        "moSurfaceIdRep_c": (NativeField("Base", "er.FUN_4bba8790"),),
        "mo_dynSurfIdArr": (
            NativeField(
                "Array",
                "items",
                "i32",
                BodyValue=(NativeField("Node", "o"),),
                CountValue="n",
                ModeValue="Positive",
            ),
        ),
    }
)
