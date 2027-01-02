# Verifier observation digests and evaluation pins

A verifier qualification can record a native observation digest without identifying its measurement file.
Earlier verifier reports hash the reopened observation object.
The rule chain needs the hash of the measurement file bytes and a path to those bytes.
An observation digest cannot serve as that file hash.

Use the observation pins from a fresh verifier report when the evidence owner can still establish blind custody.
Otherwise retain the hold.
See the [owner preflight procedure](../../../../Changes/Research/Working/Rules/BlindRuleSubmission.md#check-a-verifier-backed-evaluation).
