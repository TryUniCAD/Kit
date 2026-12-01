from convert.adapters.Fusion.Authoring.SpanAdmission.CheckSpanShape import (
    CheckSpanShape,
    IsExactSpanData,
)
from convert.adapters.Fusion.Authoring.SpanMeasurement.ArchiveProof.SpanAssetView import (
    SpanAssetView,
)
from interchange.serialization.EncodeData import ToData


# resolved graph owners permit only actual local references and dormant color to be compared separately
def HasCacheChange(Actual: SpanAssetView, Candidate: SpanAssetView) -> bool:
    for Source, Wanted in (
        (Actual.PhysicalFields, Candidate.PhysicalFields),
        (Actual.VisualFields, Candidate.VisualFields),
    ):
        Omitted = {"assetReference", "ProteinAssetManager", "CustomizedColor"}
        CheckSpanShape(
            {
                NameValue: Value
                for NameValue, Value in Source.items()
                if NameValue not in Omitted
            },
            {
                NameValue: Value
                for NameValue, Value in Wanted.items()
                if NameValue not in Omitted
            },
            "direct finish body binding",
        )
    return not IsExactSpanData(
        ToData(Actual.VisualFields["CustomizedColor"]),
        ToData(Candidate.VisualFields["CustomizedColor"]),
    )
