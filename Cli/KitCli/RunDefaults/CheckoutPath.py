from os.path import abspath as AbsolutePath, expanduser as ExpandUser
from pathlib import Path as FilePath

from convert.Security.LexicalBoundary import ResolveLexical
from convert.Security.PathBoundary import ResolveTemp, ResolveWithin


# environment selected checkouts must stay under independent operator roots before filesystem discovery
def CheckoutPath(Configured: str) -> FilePath:
    Expanded = AbsolutePath(ExpandUser(Configured))
    for RootPath in (
        FilePath.cwd(),
        FilePath.home(),
        FilePath(__file__).resolve().parents[3],
    ):
        if RootPath == FilePath(RootPath.anchor):
            continue
        try:
            return ResolveWithin(ResolveLexical(Expanded, RootPath), RootPath)
        except ValueError:
            continue
    try:
        return ResolveTemp(Expanded)
    except ValueError as Error:
        raise ValueError(
            "Environment selection requires a trusted Kit checkout inside the "
            + "working directory home installation or temporary directory; use --root otherwise"
        ) from Error
