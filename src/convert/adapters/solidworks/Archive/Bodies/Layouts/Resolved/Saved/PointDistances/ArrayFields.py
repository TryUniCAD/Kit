from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.PointDistances.PointDistanceRules import (
    PointDistanceRules,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# counted dimension arrays admit only the concrete class exercised by the preserved controls
KPointDistanceArray = PointDistanceRules(
    (
        NativeField("Node", "d", "sgValG2Dim"),
        NativeField(
            "Branch",
            "",
            BodyValue=(
                NativeField("Fail", "unsupported concrete point distance class"),
            ),
            ModeValue="Expression",
            ExpressionValue=(
                "compare",
                ("NotEq",),
                ("class_of", ("lookup", ("scope",), ("literal", "d"))),
                ("literal", "sgPntPntDist"),
            ),
        ),
    )
)
