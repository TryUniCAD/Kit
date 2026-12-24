from typing import cast as CastValue


# budget pressure must measure removable source material without omitting source evidence
def StripContextMut(Initial: dict[str, object]) -> None:
    CastValue(dict[str, object], Initial["related_context"])["sources"] = []
    for Source in CastValue(list[dict[str, object]], Initial["files"]):
        if isinstance(Source.get("before"), str) and isinstance(
            Source.get("after"), str
        ):
            Source["patch"] = None
        if isinstance(Source.get("target"), str) and Source["target"] == Source.get(
            "before"
        ):
            Source["target"] = None
            Source["target_matches_before"] = True
