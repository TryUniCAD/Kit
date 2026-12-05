from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.PlaneRefHead import (
    KPlaneRefHead,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KRefWrapperTailFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedBodyRules import (
    SavedBodyRules,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# the complete inline wrapper must preserve its geometry after the proven local reference boundary
KPlaneRefFields = SavedBodyRules(
    (
        *KPlaneRefHead,
        *KRefWrapperTailFields,
        NativeField("Scalar", "fb0", "f64"),
        NativeField("Scalar", "fb8", "f64"),
        NativeField("Scalar", "fc0", "f64"),
        NativeField("Scalar", "fc8", "f64"),
        NativeField("Embed", "fd0", "mgPoint_c.restore"),
        NativeField("Embed", "fe8", "mgVector_c.restore"),
        NativeField("Embed", "f100", "mgXform_c.restore"),
        NativeField("Embed", "f188", "mgPoint_c.restore"),
    ),
    (NativeField("Fail", "plane source reference requires saved context"),),
)
