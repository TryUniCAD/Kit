from re import IGNORECASE, search, split

from Publication.SafeText import SafeText


# operational caveats sometimes appear in generated summaries even when the prompt excludes them
def ReviewSummary(Value: object) -> str:
    return " ".join(
        Sentence
        for Sentence in split(r"(?<=[.!?])\s+|[\r\n]+", SafeText(Value).strip())
        if not search(
            r"\bbudget[ -](?:sized|limited|constrained|bounded)\b"
            r"|\b(?:token|time|cost|spending|review|context) budget\b"
            r"|\b(?:due to|within|limited by|subject to) (?:the |my |a )?budget\b"
            r"|\b(?:spending limit|API-equivalent|budget (?:limits?|constraints?|exhausted))\b",
            Sentence,
            IGNORECASE,
        )
    ).strip()
