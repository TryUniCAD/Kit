# A staged source name cannot identify the original path

Intake can stage one copy for multiple original names with identical bytes.
A ranking over that copy identifies the content, while a field row has only
the source digest. Picking the first name would silently select one alias.

The [original field identity report](../../../../Changes/Research/Supervisor/Catalogue/Integration/OriginalFieldIdentity.md)
refuses ambiguous names. Preserve the intake roster and resolve aliases
with the evidence owner before requesting a retry. The synthetic duplicate
alias case failed before report publication.
