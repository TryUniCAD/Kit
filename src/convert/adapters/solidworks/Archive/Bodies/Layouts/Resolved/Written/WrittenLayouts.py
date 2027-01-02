from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ResolvedLayouts import (
    KResolvedLayouts,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedLayouts import (
    KSavedAuxTypes,
    KSavedLayouts,
    KSavedSchemas,
    KSavedVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Written.AdmitLayouts import (
    AdmitLayouts,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Written.AxisFields import (
    KAxisFields,
    KAxisSchemas,
)

# the shared line reference connects the chosen construction axis to the revolution and its angular end
KRevolveTypes = (
    "moLineRef_w",
    "moRevEndSpec_c",
    "moRevolution_c",
)

# sketch display references stay together so both handle kinds use the same admission path
KSketchLinks = (
    "moSkDimHandleRadial_c",
    "moSkDimHandleValG2_c",
    "moSketchExtRef_w",
)

# feature and reference objects are kept apart from sketch objects so each roster stays reviewable
KWrittenFeatures = (
    "Chamfer_c",
    "ThreeDRadiusDim_c",
    "moCStringHandle_c",
    "moCompEdge_c",
    "moCompFace_c",
    "moCompProfile_c",
    "moEdgeRef_c",
    "moEndFaceSurfIdRep_c",
    "moExtObject_c",
    "moFaceRef_c",
    "moFaceRefPlnData_c",
    "moFR_c",
    "moFilletSurfIdRep_c",
    "moFromSktEntSurfIdRep_c",
    "moSurfaceIdRep_c",
    "moCompSketchEntHandle_c",
    "moCompSolidBody_c",
    "moDisplayRadialDim_c",
    "moGeneralCurveRef_w",
    "moICE_c",
    "moNotesAreaFtrFolder_c",
    "moPointBackedUpData_c",
    *KRevolveTypes,
    "moShell_c",
    *KSketchLinks,
    "moSweep_c",
    "moWireContact_c",
)

# sketch handles and dimensions share the sketch library prefix and its own serializers
KWrittenSketches = (
    "sgArcHandle",
    "sgCircleDim",
    "sgEllipseHandle",
    "sgEntHandle",
    "sgExtEnt_c",
    "sgPntPntDist",
)

# only object classes with a model derived constructor may leave the reader table for emission
KWrittenClasses = KWrittenFeatures + KWrittenSketches + tuple(KAxisFields)

# inline sketch entities and the body map have field rows but no archive class of their own
KWrittenRecords = (
    "moPartConfiguration_c.SerializeMBSMDataObjects",
    "sk.sgArc.FUN_4c585150",
    "sk.sgEllipse.Serialize",
    "sk.sgLogG2Dim.FUN_4c58b970",
)

# admitted rows extend the established writer table without replacing its measured definitions
KWrittenLayouts = MappingProxyType(
    {
        **KResolvedLayouts,
        **AdmitLayouts(
            KWrittenClasses + KWrittenRecords,
            KSavedLayouts | KAxisFields,
            KResolvedLayouts,
        ),
    }
)

# existing schema numbers stay bound to the reader roster when adding intersection data
KWrittenSchemas = MappingProxyType(
    {
        NameValue: (KSavedAuxTypes | KSavedSchemas | KAxisSchemas)[NameValue]
        for NameValue in KWrittenClasses
    }
)

# virtual dispatch values stay bound to the admitted reader class
KWrittenVirtuals = MappingProxyType(
    {
        KeyValue: SlotValue
        for KeyValue, SlotValue in KSavedVirtuals.items()
        if KeyValue[0] in KWrittenClasses
    }
)
