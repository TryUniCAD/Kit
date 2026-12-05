from Runtime.RunSourceTurns import RunSourceTurns
from Runtime.Scoped.RunScoped import RunScoped


# review mode selects preflight without changing source coverage or the shared continuation allowance
def RunTurns(
    Runtime: dict[str, object], Prompt: str, Timeout: float, Counts: dict[str, int]
) -> None:
    if Runtime.get("review_mode") == "adaptive-diff":
        RunScoped(Runtime, Prompt, Timeout, Counts)
        return
    RunSourceTurns(Runtime, Prompt, Timeout, Counts)
