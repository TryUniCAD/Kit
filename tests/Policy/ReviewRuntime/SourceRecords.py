from typing import TypedDict


# immutable identities keep transport assertions tied to the exact collector inventory
class SourceEntry(TypedDict):
    id: str
    oid: str


# decoded page checks need the same length and digest fields as the source reader
class SourceBlob(TypedDict):
    bytes: int
    sha256: str


# policy overflow must remain visible independently of successful source pagination
class SourcePolicy(TypedDict):
    omitted: list[str]
    content: str


# process checks consume the real collector manifest rather than a replacement source model
class SourceManifest(TypedDict):
    entries: list[SourceEntry]
    required: list[str]
    blobs: dict[str, SourceBlob]
    scoped_policy: SourcePolicy


# runtime requests must retain the collector digest across every subprocess boundary
class SourceBundle(TypedDict):
    sha256: str


# initial excerpt size remains constrained even when full source reads become available
class SourceScope(TypedDict):
    selected_bytes: int


# the context fields used by process checks preserve actual production serialization
class SourceContext(TypedDict):
    bundle: SourceBundle
    review_scope: SourceScope
    review_runtime: dict[str, object]
    settings: dict[str, object]
    approval_gate: dict[str, object]
    repository_name: str


# reader payload assertions require both transport encodings to use their declared byte counts
class SourcePage(TypedDict):
    encoding: str
    text: str
    content: str
    end: int
    start: int
    next: int | None


# direct reader replies must deliver their payload to the consuming transport fixture
class SourceResult(TypedDict):
    content: list[dict[str, str]]


# protocol framing stays separate from the decoded immutable page data
class SourceReply(TypedDict):
    result: SourceResult


# native publication must expose its real verdict independently of model report assertions
class SourceReview(TypedDict):
    event: str
    body: str


# native preview checks compare eligibility and the actual github review event together
class SourcePreview(TypedDict):
    eligible: bool
    review: SourceReview


# recorded counters must prove continuation uses remaining allowance instead of a fresh reservation
class SourceCall(TypedDict):
    resume: bool
    budget_units: int


# verified provider counters determine the next attempt allowance without invoking a live model
class SourceTokens(TypedDict):
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int


# each fixture attempt retains the same usage receipt structure as production execution
class SourceAttempt(TypedDict):
    turns: list[SourceTokens]


# finalization checks preserve the real spending stop instead of hiding it as success
class SourceUsage(TypedDict):
    review_budget_cents: int
    attempts: list[SourceAttempt]
    execution_status: str
    base_api_equivalent_nano_usd: int


# actual reader counters distinguish complete text delivery from unqualified opaque artifacts
class SourceDelivery(TypedDict):
    fully_read_sources: int


# runtime diagnostics must retain source evidence even when approval remains blocked
class SourceDiag(TypedDict):
    source_delivery: SourceDelivery


# initial packets must identify every required source and mandatory policy explicitly
class SourcePacket(TypedDict):
    required_sources: list[dict[str, object]]
    required_policies: list[dict[str, object]]
