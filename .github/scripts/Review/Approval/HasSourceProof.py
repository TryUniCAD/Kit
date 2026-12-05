import json as JsonTools
from subprocess import SubprocessError

from Bundle.CheckCoverage import CheckCoverage
from ObjectMap import ObjectMap


# excerpt availability cannot replace actual complete source reads or the remaining immutable input prerequisites
def HasSourceProof(Context: dict[str, object]) -> bool:
    if "bundle" not in Context:
        return bool(Context["input_complete"])
    BundleData = ObjectMap(Context["bundle"])
    Evidence = ObjectMap(Context["evidence"])
    if (
        BundleData["required_unavailable_count"]
        or BundleData["generated_unverified"]
        or Evidence["base_sha"] != Evidence["merge_base_sha"]
    ):
        return False
    if "review_scope" in Context:
        ScopeData = ObjectMap(Context["review_scope"])
        if (
            not BundleData["scope_references_complete"]
            or not ObjectMap(ScopeData["budget"])["can_run"]
            or ScopeData["unavailable_diffs"]
            or not ScopeData["generated_inputs_complete"]
            or len(
                JsonTools.dumps(Context.get("body") or "", ensure_ascii=False).encode()
            )
            > 20000
        ):
            return False
    try:
        CheckCoverage(Context)
    except (OSError, ValueError, SubprocessError):
        return False
    return True
