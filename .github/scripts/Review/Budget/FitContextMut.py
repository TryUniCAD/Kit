import json as JsonTools

from Budget.CoverContextMut import CoverContextMut
from Budget.TrimPatches import TrimPatches


# final metadata and generated receipts share the same bounded context as immutable source snapshots
def FitContextMut(
    Context: dict[str, object],
    Evidence: dict[str, object],
    Settings: dict[str, object],
    Sources: list[dict[str, object]],
) -> str:
    while True:
        CoverContextMut(
            Context, Evidence, Settings, [dict(Source) for Source in Sources]
        )
        Content = JsonTools.dumps(Context)
        if len(Content.encode()) <= 900000:
            return Content
        Trimmed = TrimPatches(Sources)
        if Trimmed != Sources:
            Sources[:] = Trimmed
            continue
        for Source in reversed(Sources):
            if any(
                isinstance(Source.get(Field), str)
                for Field in ("before", "after", "target")
            ):
                Source.update(
                    {
                        "before": None,
                        "after": None,
                        "target": None,
                        "patch": None,
                        "omitted": "Complete source exceeds the review context budget",
                    }
                )
                break
        else:
            raise ValueError("Review context exceeds the encoded input budget")
