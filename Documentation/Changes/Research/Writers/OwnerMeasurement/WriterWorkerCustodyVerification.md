# Verify writer worker custody offline

The owner comparison checks the parent observer's `Custody.json`, `Request.json`,
`Record.json`, and `Worker.log` beside every supplied observation. It compares the
request with the pinned phase request and checks all three recorded hashes, the
worker's successful exit, UTC lifetime, and the enclosed native lifetime. Worker
lifetimes must follow the native observation order without overlap. The optional
final control uses the unchanged ControlAfter request. Empty logs are valid.

`OwnerHandoff.json` retains the custody file pins. These files are local evidence,
not authenticated signatures; preserve them independently. Direct `phase` runs
have no parent custody and cannot satisfy this comparison. Existing handoffs must
be prepared again from parent-observed records. Write verification remains pending.

Verification: a synthetic subprocess smoke checks the custody binding and refusal
paths without starting a CAD application. Native acceptance remains unverified.
