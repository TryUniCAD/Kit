from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedExtrudeFields import (
    KPlaneRefTail,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Written.AxisOwnerRules import (
    AxisOwnerRules,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# only the intersection data adds a class beyond the existing datum and wrapper schemas
KAxisSchemas = MappingProxyType({"moPlaneInterAxisData_c": (1,)})

# each operand retains its own plane selection even when the datum frames share an origin
KAxisOperands = (
    *AxisOwnerRules("f80", "moPlaneRef_w"),
    *AxisOwnerRules("f88", "moPlaneRef_w"),
    NativeField(
        "Branch",
        "",
        BodyValue=(NativeField("Fail", "intersection axis repeats a plane wrapper"),),
        ModeValue="Expression",
        ExpressionValue=(
            "compare",
            ("Is",),
            ("lookup", ("scope",), ("literal", "f80")),
            ("lookup", ("scope",), ("literal", "f88")),
        ),
    ),
)

# finite intersection axes carry both the displayed endpoints and their signed supporting line
KAxisFields = MappingProxyType(
    {
        "moRefAxis_c": (
            NativeField("Base", "moRefGeom_c"),
            *AxisOwnerRules("f700", "moPlaneInterAxisData_c"),
        ),
        "moPlaneInterAxisData_c": (
            NativeField("Embed", "f18", "mgPoint_c.restore"),
            NativeField("Embed", "f30", "mgPoint_c.restore"),
            NativeField("Scalar", "f08", "f64"),
            NativeField("Scalar", "f10", "f64"),
            NativeField("Embed", "f50", "mgVector_c.restore"),
            NativeField("Embed", "f68", "mgPoint_c.restore"),
            *KAxisOperands,
        ),
        "moPlaneRef_w": (
            *KAnchorContext,
            *AxisOwnerRules("f58", "moCompRefPlane_c"),
            *KPlaneRefTail,
        ),
    }
)
