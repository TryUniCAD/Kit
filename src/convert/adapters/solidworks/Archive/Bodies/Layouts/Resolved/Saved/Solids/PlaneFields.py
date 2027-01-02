from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import (
    KAnchorContext,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# constrained planes keep up to three picked references after their solved plane
KConstraintPlane = (
    NativeField("Base", "moRefPlnData_c.serializePlaneData"),
    NativeField("Node", "f88", "moConstraintRefplaneInterfaceData_c"),
)

# derived planes and the mass centre keep their inputs beside the solved geometry
KPlaneFields = MappingProxyType(
    {
        "moCenterOfMass_c": (
            NativeField("Base", "moRefGeom_c"),
            NativeField("Scalar", "f730", "i32"),
            NativeField("Scalar", "f734", "i32"),
            NativeField("Scalar", "f738", "i32"),
            NativeField("Scalar", "f73c", "u32"),
        ),
        "moCenterOfMassRefPoint_c": (NativeField("Base", "moRefGeom_c"),),
        "moConstraintCoincLineAtAnglePlaneRefplaneData_c": (
            *KConstraintPlane,
            NativeField("Scalar", "f148", "i32"),
            NativeField("Node", "f150", "moDisplayAngularDim_c"),
        ),
        "moConstraintCoincPlaneRefplaneData_c": KConstraintPlane,
        "moConstraintMidPlaneRefplaneData_c": KConstraintPlane,
        "moConstraintPrllPlnTanOneCylinderRefplaneData_c": KConstraintPlane,
        "moConstraintRefplaneInterfaceData_c": (
            NativeField("Node", "f08"),
            NativeField("Node", "f10"),
            NativeField("Node", "f18"),
        ),
        "moFacePtRefPlnData_c": (
            *KAnchorContext,
            NativeField("Base", "moRefPlnData_c.serializePlaneData"),
            NativeField("Node", "f88", "moPointRef_w"),
            NativeField("Embed", "f90", "moPlaneRef_w"),
            NativeField("Scalar", "f98", "i32"),
            NativeField("Scalar", "f9c", "i32"),
        ),
        "moPTSRefPlnData_c": (
            NativeField("Base", "moRefPlnData_c.serializePlaneData"),
            NativeField("Node", "f88", "moPointRef_w"),
            NativeField("Node", "f98", "moDisplayDim_c"),
            NativeField("Scalar", "fa0", "i32"),
            NativeField("Scalar", "fa4", "i32"),
            NativeField("Embed", "fa8", "mgVector_c.restore"),
            NativeField("Embed", "fc0", "mgVector_c.restore"),
            NativeField("Scalar", "fd8", "u16"),
        ),
        "moRefPlaneAngleGeom_c": (
            NativeField("Base", "moRefPlaneGeometry_c"),
            NativeField("Scalar", "f38", "f64"),
            NativeField("Scalar", "f40", "u8"),
        ),
        "moRefPlaneCoincidentGeom_c": (NativeField("Base", "moRefPlaneGeometry_c"),),
        "moRefPlaneGeometry_c": (
            NativeField("Node", "f08", "moRefWrapper_c"),
            NativeField("Scalar", "u", "f64"),
            NativeField("Scalar", "v", "f64"),
            NativeField("Embed", "f20", "mgPoint_c.restore"),
        ),
        "moRefPlaneMidPlaneGeom_c": (
            NativeField("Base", "moRefPlaneGeometry_c"),
            NativeField("Scalar", "f38", "u8"),
        ),
        "moRefPlaneParallelGeom_c": (NativeField("Base", "moRefPlaneGeometry_c"),),
        "moRefPlaneTangentGeom_c": (
            NativeField("Base", "moRefPlaneGeometry_c"),
            NativeField("Scalar", "f38", "u8"),
        ),
    }
)
