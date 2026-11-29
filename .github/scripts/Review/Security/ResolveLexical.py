from os.path import abspath as AbsolutePath
from pathlib import Path


# lexical containment must reject traversal before paths reach filesystem resolution
def ResolveLexical(PathValue: str, RootPaths: tuple[Path, ...]) -> Path:
    LexicalPath = Path(AbsolutePath(PathValue))
    for AliasRoot, CanonRoot in (
        (Path("/var"), Path("/private/var")),
        (Path("/tmp"), Path("/private/tmp")),
        (Path("/etc"), Path("/private/etc")),
    ):
        if LexicalPath.is_relative_to(AliasRoot) and AliasRoot.resolve() == CanonRoot:
            LexicalPath = CanonRoot / LexicalPath.relative_to(AliasRoot)
            break
    if not any(LexicalPath.is_relative_to(RootPath) for RootPath in RootPaths):
        raise ValueError("Review path escapes its fixed workspace roots")
    return LexicalPath
