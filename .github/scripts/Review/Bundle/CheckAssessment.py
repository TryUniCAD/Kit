from Approval.HasPlanProof import HasPlanProof
from Bundle.CheckCoverage import CheckCoverage


# scoped assessment completion retains its declared code scope while planning proof remains mandatory in every mode
def CheckAssessment(Context: dict[str, object]) -> None:
    if not HasPlanProof(Context):
        raise ValueError("Complete trusted planning proof is required")
    if "review_scope" not in Context:
        CheckCoverage(Context)
