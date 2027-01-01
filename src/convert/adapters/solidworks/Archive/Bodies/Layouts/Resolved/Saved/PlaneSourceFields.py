from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.PlaneRefFields import (
    KPlaneRefFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedBodyRules import (
    SavedBodyRules,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.OffsetLink import (
    OffsetLink,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# the distance link uses the saved display base only when reading a saved source
KOffsetDisplay = SavedBodyRules(
    (NativeField("Node", "f98", "moDisplayDim_c"),),
    OffsetLink("f98", "moDisplayDistanceDim_c"),
)

# offset owners must retain their actual reference and control without admitting unrelated plane constructors
KSavedPlaneFields = MappingProxyType(
    {
        "moFaceRefPlnData_c": (
            NativeField(
                "Branch",
                "model_compressed_stream",
                OtherValue=(
                    NativeField(
                        "Fail", "offset plane requires the resolved part stream"
                    ),
                ),
                ModeValue="Context",
            ),
            NativeField("Base", "moRefPlnData_c.serializePlaneData"),
            NativeField("Embed", "f90", "moFaceRefPlnData_c.OffsetPlaneRef"),
            *KOffsetDisplay,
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
        "moFaceRefPlnData_c.OffsetPlaneRef": KPlaneRefFields,
    }
)
