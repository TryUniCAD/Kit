# Deterministic reviewer authentication fixture

The native reviewer container check now receives a controlled HTTP 401 from
an ephemeral local fixture instead of depending on public API routing with
an invalid key. The fixture uses the pinned real Codex client and the
existing production container arguments with only its test provider endpoint
changed. Container access uses the existing host-gateway fixture pattern.

The assertion requires a completed HTTP rejection, a nonzero client exit,
reader initialization and tool discovery, no source reads and no review
output. Timeout, connection failure or a different response do not pass.
The independent production TLS and read-only mount checks remain required.
No real account credential is used or published.

Queue candidate `22123829bf5ae2413478de4f73728fcf93c0fdb5` failed because
public WebSocket connection errors did not establish authentication rejection.
The pinned CLI 0.171.0 fixture and existing bundle process passed locally.
Native Linux Docker acceptance remains pending because local Docker is
unavailable; a new candidate must pass the unchanged container gate.
