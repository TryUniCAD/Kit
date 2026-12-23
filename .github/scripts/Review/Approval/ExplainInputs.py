from typing import cast

from ObjectMap import ObjectMap


# contributors need the specific missing evidence to resolve a coverage decision without guessing
def ExplainInputs(Context: dict[str, object]) -> str:
    Bundle = ObjectMap(Context.get("bundle", {}))
    Scope = ObjectMap(Context.get("review_scope", {}))
    Evidence = ObjectMap(Context["evidence"])
    if Bundle.get("required_unavailable"):
        First = ObjectMap(cast(list[object], Bundle["required_unavailable"])[0])
        return (
            f"The reviewer could not read required source {str(First['path'])[:180]}."
        )
    if Bundle.get("generated_unverified"):
        return "The reviewer could not reproduce the generated planning files from their source inputs."
    if Scope.get("generated_inputs_complete") is False:
        return "The review lacked the complete inputs for the generated planning files."
    if Bundle.get("scope_policy_complete") is False:
        return "The reviewer could not verify the full repository policy."
    if Bundle.get("scope_references_complete") is False:
        return "The reviewer could not verify the evidence referenced by the PR."
    if Scope and Evidence.get("base_sha") != Evidence.get("merge_base_sha"):
        return "The target branch changed since the common ancestor. Update the branch and request another review."
    for Field in ("unavailable_diffs", "material_excluded"):
        if Scope.get(Field):
            return f"The reviewer lacked the full required change to {str(cast(list[object], Scope[Field])[0])[:180]}."
    return "Required review inputs were missing. Supply the missing evidence and request another review."
