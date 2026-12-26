from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedLayouts import (
    KResolvedLayouts,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedLayouts import (
    KSavedLayouts,
    KSavedSchemas,
    KSavedVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Written.AdmitLayouts import (
    AdmitLayouts,
)

# only object classes with a model derived constructor may leave the reader table for emission
KWrittenClasses = (
    "moDisplayRadialDim_c",
    "moSkDimHandleRadial_c",
    "sgArcHandle",
    "sgCircleDim",
    "sgEllipseHandle",
    "sgEntHandle",
)

# inline sketch entities and the body map have field rows but no archive class of their own
KWrittenRecords = (
    "moPartConfiguration_c.SerializeMBSMDataObjects",
    "sk.sgArc.FUN_4c585150",
    "sk.sgEllipse.Serialize",
)

# admitted rows extend the established writer table without replacing its measured definitions
KWrittenLayouts = MappingProxyType(
    {
        **KResolvedLayouts,
        **AdmitLayouts(
            KWrittenClasses + KWrittenRecords, KSavedLayouts, KResolvedLayouts
        ),
    }
)

# schema numbers come from the same reader roster as their field rows
KWrittenSchemas = MappingProxyType(
    {NameValue: KSavedSchemas[NameValue] for NameValue in KWrittenClasses}
)

# virtual dispatch values stay bound to the admitted reader class
KWrittenVirtuals = MappingProxyType(
    {
        KeyValue: SlotValue
        for KeyValue, SlotValue in KSavedVirtuals.items()
        if KeyValue[0] in KWrittenClasses
    }
)
