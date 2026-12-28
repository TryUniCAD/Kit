from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# sketch shape records follow the loader order for file version 19000 and are read only from saved parts
KShapeFields = MappingProxyType(
    {
        "mo3DPlaneBackedUpData_c": (
            NativeField("Embed", "root", "mgPoint_c.restore"),
            NativeField("Embed", "x_axis", "mgVector_c.restore"),
            NativeField("Embed", "y_axis", "mgVector_c.restore"),
        ),
        "mo3DProfileFeature_c": (NativeField("Base", "moProfileFeature_c"),),
        "moCurveInFile_c": (
            NativeField("Base", "moReferenceCurve_c"),
            NativeField("Text", "file_name"),
            NativeField(
                "Array",
                "points",
                "i32",
                BodyValue=(NativeField("Embed", "point", "mgPoint_c.restore"),),
                CountValue="npoints",
                ModeValue="Positive",
            ),
            NativeField("Node", "f7a0", "moPointRef_w"),
        ),
        "moSkIntersectInfo_c": (
            NativeField("Scalar", "f08", "u16"),
            NativeField("Scalar", "f0c", "i32"),
            NativeField("Scalar", "f10", "i32"),
            NativeField("Scalar", "f14", "i32"),
            NativeField("Scalar", "f18", "i32"),
        ),
        "sg3DPlane": (
            NativeField("Base", "sk.sg2DEnt.FUN_4c583460"),
            NativeField("Embed", "root", "mgPoint_c.restore"),
            NativeField("Embed", "x_axis", "mgVector_c.restore"),
            NativeField("Embed", "y_axis", "mgVector_c.restore"),
            NativeField("Scalar", "f120", "f64"),
            NativeField("Scalar", "f128", "f64"),
            NativeField("Scalar", "f130", "f64"),
            NativeField("Scalar", "f138", "f64"),
            NativeField("Scalar", "range0", "f64"),
            NativeField("Scalar", "range1", "f64"),
            NativeField("Scalar", "range2", "f64"),
            NativeField("Scalar", "range3", "f64"),
            NativeField("Scalar", "f180", "u8"),
            NativeField("Scalar", "has_name", "u8"),
            NativeField(
                "Branch",
                "has_name",
                BodyValue=(NativeField("Text", "f188"),),
                ModeValue="Nonzero",
            ),
            NativeField("Scalar", "f190", "f64"),
            NativeField("Scalar", "has_f158", "u8"),
            NativeField(
                "Branch",
                "has_f158",
                BodyValue=(NativeField("Embed", "f158", "mgPoint_c.restore"),),
                ModeValue="Nonzero",
            ),
        ),
        "sg3DPlaneHandle": (NativeField("Base", "sk.sgEntHandle.Serialize"),),
        "sgLogG3Dim": (
            NativeField("Base", "sk.sgLogDim.Serialize"),
            NativeField("Node", "h1", "sgEntHandle"),
            NativeField("Node", "h2", "sgEntHandle"),
            NativeField("Node", "h3", "sgEntHandle"),
            NativeField("Node", "ext1", "sgEntHandle"),
            NativeField("Node", "ext2", "sgEntHandle"),
            NativeField("Node", "ext3", "sgEntHandle"),
        ),
        "sgParabola": (
            NativeField("Base", "sk.sgSegment.FUN_4c590920"),
            NativeField("Scalar", "focus", "i32"),
            NativeField("Scalar", "apex", "i32"),
            NativeField("Scalar", "shoulder", "i32"),
            NativeField("Scalar", "top_vertex", "i32"),
            NativeField("Scalar", "eccentricity", "f64"),
            NativeField("Scalar", "rho", "f64"),
            NativeField("Scalar", "geometry_type", "u16"),
        ),
        "sgParabolaHandle": (NativeField("Base", "sk.sgEntHandle.Serialize"),),
    }
)
