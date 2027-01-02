from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.DimensionFields import (
    KDimensionFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# reference geometry owners must keep their operands and placement for native comparison
KSavedDatumFields = MappingProxyType(
    {
        "moAlongCurveRefPointData_c": (
            NativeField("Node", "curve"),
            NativeField("Scalar", "a", "f64"),
            NativeField("Scalar", "b", "f64"),
            NativeField("Scalar", "c", "i32"),
            NativeField("Scalar", "d", "i32"),
            NativeField("Node", "dim", "moDisplayDim_c"),
            NativeField("Scalar", "e", "i32"),
            NativeField("Scalar", "f", "i32"),
        ),
        "moCoordSys_c": (
            NativeField("Base", "moRefGeom_c"),
            NativeField("Node", "origin"),
            NativeField("Scalar", "first", "u16"),
            NativeField("Scalar", "second", "u16"),
            NativeField("Node", "line1"),
            NativeField("Node", "line2"),
            NativeField("Scalar", "x", "u8"),
            NativeField("Scalar", "y", "u8"),
            NativeField("Scalar", "z", "u8"),
            NativeField("Embed", "position", "mgPoint_c.restore"),
            NativeField("Scalar", "a", "i32"),
            NativeField("Scalar", "b", "i32"),
            NativeField("Scalar", "nx", "f64"),
            NativeField("Scalar", "ny", "f64"),
            NativeField("Scalar", "nz", "f64"),
        ),
        "moDisplayDim_c": (NativeField("Base", "moDisplayDim_c.FUN_4c82c3d0"),),
        "moFaceCenterRefPointData_c": (
            NativeField("Node", "face", "moSingleFaceRef_w"),
        ),
        "moLineCSysAxisData_c": (
            NativeField(
                "Array",
                "refs",
                "Count",
                BodyValue=(NativeField("Node", "o"),),
                CountValue="n",
            ),
            NativeField("Embed", "direction", "mgVector_c.restore"),
        ),
        "moPerLinePtRefPlnData_c": (
            NativeField("Base", "moRefPlnData_c.serializePlaneData"),
            NativeField("Node", "f88"),
            NativeField("Node", "f90"),
            NativeField("Scalar", "f98", "i32"),
            NativeField("Scalar", "f9c", "i32"),
            NativeField("Scalar", "fa0", "u16"),
            NativeField("Scalar", "fa4", "i32"),
        ),
        "moRefAxis_c": (
            NativeField("Base", "moRefGeom_c"),
            NativeField("Node", "data"),
        ),
        "moRefPoint_c": (
            NativeField("Base", "moRefGeom_c"),
            NativeField("Node", "f700"),
            NativeField("Node", "f6f8", "moProfileFeature_c"),
            NativeField("Node", "f708", "moSurfaceRef_w"),
        ),
        "moRefThreePtsData_c": (
            NativeField("Base", "moRefPlnData_c.serializePlaneData"),
            NativeField("Node", "f88"),
            NativeField("Node", "f90"),
            NativeField("Node", "f98"),
        ),
        "moScalerDim_c": (NativeField("Base", "moFeatureDim_c.FUN_4c833f00"),),
        "moScalerParameter_c": KDimensionFields["moLengthParameter_c"],
        "moTwoPtsAxisData_c": (
            NativeField("Embed", "p18", "mgPoint_c.restore"),
            NativeField("Embed", "p30", "mgPoint_c.restore"),
            NativeField("Scalar", "f08", "f64"),
            NativeField("Scalar", "f10", "f64"),
            NativeField("Embed", "v50", "mgVector_c.restore"),
            NativeField("Embed", "p68", "mgPoint_c.restore"),
            NativeField("Node", "f80", "moPointRef_w"),
            NativeField("Node", "f88", "moPointRef_w"),
        ),
    }
)
