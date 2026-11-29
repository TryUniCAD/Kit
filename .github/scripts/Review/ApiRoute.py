import re as RegexTools

# routes may contain only literal path segments and simple query pairs so no value can become a cli option or host
KRoutePattern = RegexTools.compile(
    r"(?:repos|orgs|apps|users)/[A-Za-z0-9_.%\[\]-]+(?:/[A-Za-z0-9_.%\[\]-]+)*(?:\?[A-Za-z0-9_.,=&%+-]+)?"
)


# every gh api request needs one strict route grammar before it reaches a process argument
def ApiRoute(Route: str) -> str:
    CheckedRoute = RegexTools.sub(
        r"/compare/[0-9a-f]{40}\.\.\.[0-9a-f]{40}(?=\?|$)", "/compare/revisions", Route
    )
    if KRoutePattern.fullmatch(Route) is None or ".." in CheckedRoute:
        raise ValueError("Unexpected API route")
    return Route
