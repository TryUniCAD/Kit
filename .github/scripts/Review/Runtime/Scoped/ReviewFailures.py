# only known failure descriptions may cross from private execution into a public report
KReviewFailures = {
    "context_bound": "The reviewer could not prepare a usable set of changes. Split the change and request another review.",
    "preflight_mismatch": "The review input did not match the prepared scope. Request a fresh review.",
    "invalid_report": "The returned assessment failed validation. Request a fresh review of this revision.",
    "model_returned": "The reviewer finished without returning an assessment. Request another review.",
    "timeout": "The reviewer timed out before returning an assessment. Request another review.",
    "interrupted": "The review stopped before the assessment was ready. Request another review.",
    "authentication": "The reviewer could not sign in. Restore reviewer access and request another review.",
    "unavailable": "The review service was unavailable. Request another review when service resumes.",
    "failed": "The reviewer failed before returning an assessment. Check the workflow run and request another review.",
}
