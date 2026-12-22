from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# polygons and circular patterns share one record so members links and counts stay joined
KSavedPatternFields = MappingProxyType(
    {
        "moDisplayCircularPattCntDim_c": (
            NativeField("Base", "moDisplayDim_c.FUN_4c82c3d0"),
        ),
        "moIntegerParameter_c": (
            NativeField("Base", "dm.moParameter_c.FUN_4c17a330"),
            NativeField("Scalar", "f58", "i32"),
            NativeField(
                "Branch",
                "",
                OtherValue=(
                    NativeField("Scalar", "f60", "u8"),
                    NativeField(
                        "Branch",
                        "f60",
                        BodyValue=(NativeField("Scalar", "f5c", "i32"),),
                        ModeValue="Nonzero",
                    ),
                ),
                ModeValue="Expression",
                ExpressionValue=(
                    "compare",
                    ("NotEq",),
                    (
                        "BitAnd",
                        (
                            "lookup_or",
                            ("context",),
                            ("literal", "conditions"),
                            ("literal", 0),
                        ),
                        ("literal", 128),
                    ),
                    ("literal", 0),
                ),
            ),
        ),
        "moSkDimHandleCircularPattCnt_c": (
            NativeField("Base", "moSkDimHandle_c.Serialize"),
        ),
        "sgCircularPattCntDim": (
            NativeField("Base", "sk.sgValDim.FUN_4c59ea80"),
            NativeField("Scalar", "pattern_pos", "i32"),
        ),
        "sgCircularPattCon": (
            NativeField("Base", "sk.sgLogG2Dim.FUN_4c58b970"),
            NativeField("Scalar", "pattern_pos", "u16"),
            NativeField("Scalar", "next_con", "u16"),
            NativeField("Scalar", "last_con", "u16"),
            NativeField("Scalar", "this_con", "u16"),
            NativeField("Scalar", "multiplier", "u16"),
            NativeField("Scalar", "auto_points", "u16"),
            NativeField("Scalar", "xscale", "i32"),
            NativeField("Scalar", "yscale", "i32"),
        ),
        "sgCircularPattern": (
            NativeField("Base", "sgPattern"),
            NativeField("Scalar", "patt_arr_pos", "u16"),
            NativeField("Scalar", "open", "u16"),
            NativeField("Scalar", "num", "u16"),
            NativeField("Scalar", "user_num", "u16"),
            NativeField("Embed", "centre", "mgPoint_c.restore"),
            NativeField("Node", "line0", "sgLineHandle"),
            NativeField("Node", "line1", "sgLineHandle"),
            NativeField("Scalar", "had_lines", "u16"),
            NativeField("Node", "circle", "sgArcHandle"),
            NativeField("Scalar", "had_circle", "u16"),
            NativeField("Scalar", "is_polygon", "u16"),
            NativeField("Node", "centre_point", "sgPointHandle"),
            NativeField("Scalar", "had_centre_point", "u16"),
            NativeField("Scalar", "is_edge_centre", "u16"),
            NativeField("Node", "circle_ref", "moCircleRef_w"),
            NativeField("Node", "cnt_dim", "sgCircularPattCntDim"),
        ),
        "sgPattern": (
            NativeField("Scalar", "patt_head_pos", "i32"),
            NativeField("Scalar", "num_visible", "i32"),
            NativeField("Scalar", "cnt_dim_visible", "i32"),
            NativeField("Node", "note_pattern", "moNotePattern_c"),
        ),
    }
)
