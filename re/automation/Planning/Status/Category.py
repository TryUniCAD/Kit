import re


OPTIONS = {
    "Planned": ("GRAY", "Unstarted inventory or proposed work; no runtime claim"),
    "Todo": ("GREEN", "Queued or explicitly available bounded work"),
    "In Progress": ("YELLOW", "A current worker or explicit bounded claim is active"),
    "Blocked": ("RED", "Waiting on evidence, resources, recovery or a prerequisite"),
    "Verification": ("BLUE", "Decoder receipts or implementation await qualification"),
    "In Review": ("PURPLE", "An open delivery awaits review, CI or queue acceptance"),
    "Tracking": ("PINK", "Unfinished parent milestone; child progress is separate"),
    "Needs Triage": ("ORANGE", "Historical or unknown state requires fresh ownership/evidence"),
    "Cancelled": ("GRAY", "Cancelled, superseded or closed without merging"),
    "Done": ("PURPLE", "The recorded bounded exit is complete; ownership is retained"),
}


def category(status, kind="", identity="", *, historical=False):
    status = str(status).strip().lower()
    if kind == "Merged PR":
        return "Done"
    if kind == "Closed PR" or status in {"cancelled", "canceled", "superseded"}:
        return "Cancelled"
    if kind == "Open PR" or status in {"open", "in review", "review"}:
        return "In Review"
    if status in {"complete", "done"}:
        return "Done"
    if status in {"blocked", "failed", "rejected", "paused", "waiting_application", "waiting_evidence", "awaiting_capture", "recipe_unavailable"}:
        return "Blocked"
    if status in {"checking", "verification", "completed", "read", "waiting_ci"}:
        return "Verification"
    if status in {"active", "running", "in progress"}:
        if re.fullmatch(r"[AB]\d\d", identity) or kind == "SDK scope":
            return "Tracking"
        return "Needs Triage" if historical else "In Progress"
    if status in {"available", "queued", "todo"}:
        return "Todo"
    if status in {"planned", "proposed", "unverified", "not_selected"}:
        return "Planned"
    return "Needs Triage"


def decoder_category(states, paused=False):
    states = set(states)
    if "running" in states:
        return "In Progress"
    if paused or states & {"failed", "rejected", "waiting_application", "waiting_evidence", "blocked", "awaiting_capture", "recipe_unavailable"}:
        return "Blocked"
    if states & {"waiting_ci", "completed", "read"} and states <= {"waiting_ci", "completed", "read"}:
        return "Verification"
    if "queued" in states:
        return "Todo"
    return category(next(iter(states))) if len(states) == 1 else "Needs Triage"


def imported_status(item, current, recorded=None):
    if current in {"Done", "In Progress"}:
        return current
    target = category(item["Status"], item["Kind"], item["Id"], historical=True)
    if current not in {None, "Planned", "Todo", "In Progress", target}:
        return current
    if recorded and str(recorded).lower() != str(item["Status"]).lower():
        return current
    return target
