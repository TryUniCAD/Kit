# only known failure descriptions may cross from private execution into a public report
KReviewFailures = {
    "context_bound": "The reviewer could not prepare a usable set of changes. Split the change and request another review.",
    "preflight_mismatch": "The review input did not match the prepared scope. Request a fresh review.",
    "invalid_report": "The returned assessment failed validation. Request a fresh review of this revision.",
    "model_returned": "The reviewer finished without returning an assessment. Request another review.",
    "timeout": "The reviewer timed out before returning an assessment. Request another review.",
    "interrupted": "The review stopped before the assessment was ready. Request another review.",
    "authentication": "The reviewer could not sign in. Restore reviewer access and request another review.",
    "access": "The service denied access to the reviewer. Check account permissions before requesting another review.",
    "model": "The configured review model is unavailable to this account. Verify model access and request another review.",
    "context": "The review service rejected the size of the input. Split the changes and request another review.",
    "limited": "The service temporarily limited review requests. Request another review once service resumes.",
    "configuration": "The review service or client rejected the request settings. Check the reviewer configuration and request another review.",
    "certificate": "The reviewer could not verify the service certificate. Check the runtime trust settings before requesting another review.",
    "connection": "The connection to the service failed before an assessment was available. Check connectivity and request another review.",
    "unavailable": "The review service was unavailable. Request another review when service resumes.",
    "failed": "The reviewer failed before returning an assessment. Check the workflow run and request another review.",
}
