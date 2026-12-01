from collections.abc import Mapping

from convert.adapters.Fusion.Authoring.SpanMeasurement.NativeProof.Observation.CheckParameters import (
    CheckParameters,
)
from convert.adapters.Fusion.Authoring.SpanMeasurement.NativeProof.ProofJson import (
    ReadProofJson,
)
from convert.adapters.Fusion.Authoring.SpanMeasurement.NativeProof.ProofValues import (
    ProofMap,
    ProofObject,
    RequireProof,
)
from convert.Formats.Fusion.DocumentCodec.PartFeatures.SpanAuthoring.EvaluatePlainMm import (
    EvaluatePlainMm,
)
from convert.Formats.Fusion.DocumentCodec.PartFeatures.SpanAuthoring.SpanRequest import (
    SpanRequest,
)


# native task expectations must agree with the independent pure model used to check observations
def CheckTaskState(Value: object, Request: SpanRequest) -> None:
    Expected = ProofMap(
        Value,
        {
            "parameters",
            "bodies",
            "timeline",
            "parametric",
            "profiles",
            "user_parameter_count",
            "literal_bits",
            "expected_feature_owner",
        },
        "native task expectation",
    )
    CheckParameters(
        Expected["parameters"],
        Request,
        EvaluatePlainMm(Request.AlongExpression),
        EvaluatePlainMm(Request.AgainstExpression),
    )


# compare the retained dispatch task without opening paths or trusting its expectations as measurements
def CheckTask(
    Payload: bytes,
    Scope: Mapping[str, object],
    BaseState: SpanRequest,
    State: SpanRequest,
    Edited: SpanRequest | None,
) -> None:
    Fields = {"case", "build", "expected", "spec", "stage", "sha256"}
    if Edited is not None:
        Fields.add("probe")
    TaskBytes = ProofMap(ReadProofJson(Payload), Fields, "native task")
    for NameValue, Source in (
        ("stage", "stage"),
        ("case", "case"),
        ("build", "application_build"),
        ("sha256", "input_sha256"),
    ):
        RequireProof(TaskBytes[NameValue] == Scope[Source], f"native task {NameValue}")
    TaskSpec = ProofObject(TaskBytes["spec"], "native task specification")
    RequireProof(
        TaskSpec.get("along_expression") == BaseState.AlongExpression
        and TaskSpec.get("against_expression") == BaseState.AgainstExpression
        and TaskSpec.get("mode") == "literal_two_sided",
        "native task baseline expression scope",
    )
    CheckTaskState(TaskBytes["expected"], State)
    if Edited is not None:
        Probe = ProofMap(
            TaskBytes["probe"],
            {"driver", "edit_expression", "edited_expected"},
            "native task edit",
        )
        Along = Scope["stage"] == "Probe1Candidate"
        EditText = Edited.AlongExpression if Along else Edited.AgainstExpression
        RequireProof(
            Probe["driver"] == ("d1" if Along else "d3")
            and Probe["edit_expression"] == EditText,
            "native task edit role and expression",
        )
        CheckTaskState(Probe["edited_expected"], Edited)
