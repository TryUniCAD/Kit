from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.SketchFields import (
    KSketchFields,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# simple holes reuse the extrusion body while their walls and scope need their own identities
KSavedHoleFields = MappingProxyType(
    {
        "moCompSolidBody_c": (
            NativeField("Base", "moCompRef_c"),
            NativeField("Node", "f0"),
            NativeField(
                "Array",
                "refs",
                "u32",
                BodyValue=(NativeField("Scalar", "v", "u32"),),
                CountValue="count",
            ),
            NativeField("Scalar", "f108", "i32"),
            NativeField("Scalar", "f104", "i32"),
            NativeField("Scalar", "f100", "i32"),
        ),
        "moEndFace3IntSurfIdRep_c": (
            NativeField("Base", "er.FUN_4bba8790"),
            NativeField("Scalar", "f38", "i32"),
            NativeField("Scalar", "f3c", "i32"),
            NativeField("Scalar", "f40", "i32"),
        ),
        "moFromSktEnt3IntSurfIdRep_c": (
            NativeField("Base", "er.FUN_4bba8790"),
            NativeField("Scalar", "f38", "i32"),
            NativeField("Scalar", "f3c", "i32"),
            NativeField("Scalar", "f40", "i32"),
        ),
        "moSketchHole": (NativeField("Base", "moExtrusion_c"),),
        "sgPntPntHorDist": KSketchFields["sgPntPntDist"],
        "sgPntPntVertDist": KSketchFields["sgPntPntDist"],
    }
)
