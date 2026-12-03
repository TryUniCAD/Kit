from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# both configuration paths need the same diagnostic for unqualified metadata
KMasterOptionalTextError = (
    "SOLIDWORKS sheet metal master has unsupported optional feature text"
)

# field presence must stay distinct from any value supplied by the model
KMissingMasterText = object()

# this native branch still needs an independent witness in the master profile
KMasterOptionalTextGuard = NativeField(
    "Branch",
    "has_f1e8",
    BodyValue=(NativeField("Fail", KMasterOptionalTextError),),
    ModeValue="Expression",
    ExpressionValue=(
        "Or",
        (
            "compare",
            ("NotEq",),
            ("lookup_or", ("scope",), ("literal", "has_f1e8"), ("literal", 0)),
            ("literal", 0),
        ),
        (
            "compare",
            ("IsNot",),
            (
                "lookup_or",
                ("scope",),
                ("literal", "f1e8"),
                ("literal", KMissingMasterText),
            ),
            ("literal", KMissingMasterText),
        ),
    ),
)

# the two master entry points need one transactional field admission rule
KMasterFields = (
    KMasterOptionalTextGuard,
    NativeField("Base", "moFeature_c"),
    KMasterOptionalTextGuard,
    NativeField("Length", "n370", "i32", CountValue="f358"),
    NativeField(
        "Branch",
        "n370",
        BodyValue=(NativeField("Fail", "nonempty sheet metal master body list"),),
        ModeValue="NotEquals",
    ),
)
