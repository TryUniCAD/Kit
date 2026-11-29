import re as RegexTools
from urllib.parse import unquote, unquote_plus

# routes may contain only literal path segments and simple query pairs so no value can become a cli option or host
KRoutePattern = RegexTools.compile(
    r"(?:repos|orgs|apps|users)/[A-Za-z0-9_.%\[\]-]+(?:/[A-Za-z0-9_.%\[\]-]+)*(?:\?[A-Za-z0-9_.,=&%+-]+)?"
)

# decoded segments must not reintroduce separators traversal or further escapes
KSegmentBlock = frozenset("/\\?#%")


# every gh api request needs one strict route grammar before it reaches a process argument
def ApiRoute(Route: str) -> str:
    if KRoutePattern.fullmatch(Route) is None:
        raise ValueError("Unexpected API route")
    PathText, _, QueryText = Route.partition("?")
    for Segment in PathText.split("/"):
        Decoded = unquote(Segment)
        if (
            Decoded in ("", ".", "..")
            or KSegmentBlock & set(Decoded)
            or not Decoded.isprintable()
        ):
            raise ValueError("Unexpected API route")
    for QueryPair in QueryText.split("&") if QueryText else ():
        Decoded = unquote_plus(QueryPair)
        if set("#\\") & set(Decoded) or not Decoded.isprintable():
            raise ValueError("Unexpected API route")
    return Route
