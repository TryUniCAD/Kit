from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.PlaneRefFields import (
    KPlaneRefFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedBodyRules import (
    SavedBodyRules,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# offset owners must retain their actual reference and control without admitting unrelated plane constructors
KSavedPlaneFields = MappingProxyType(
    {
        "moFaceRefPlnData_c": SavedBodyRules(
            (
                NativeField("Base", "moRefPlnData_c.serializePlaneData"),
                NativeField("Embed", "f90", "moFaceRefPlnData_c.OffsetPlaneRef"),
                NativeField("Node", "f98", "moDisplayDim_c"),
                NativeField("Scalar", "fa0", "i32"),
                NativeField("Scalar", "fa4", "i32"),
                NativeField(
                    "Present",
                    "has_fa8",
                    "i32",
                    BodyValue=(NativeField("Fail", "unqualified plane data wrapper"),),
                ),
                NativeField("Scalar", "fb4", "i32"),
            ),
            (NativeField("Fail", "plane source geometry requires saved context"),),
        ),
        "moFaceRefPlnData_c.OffsetPlaneRef": KPlaneRefFields,
    }
)
