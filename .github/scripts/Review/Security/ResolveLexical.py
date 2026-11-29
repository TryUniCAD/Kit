from os.path import abspath as AbsolutePath
from pathlib import Path


# lexical containment must reject traversal while retaining filesystem symlink semantics
def ResolveLexical(PathValue: str, RootPaths: tuple[Path, ...]) -> Path:
    InputPath = Path(PathValue)
    if not InputPath.is_absolute():
        InputPath = Path.cwd() / InputPath
    LexicalPath = Path(AbsolutePath(InputPath))
    for RootPath in RootPaths:
        if LexicalPath.is_relative_to(RootPath):
            return InputPath
        if not RootPath.is_relative_to("/private"):
            continue
        AliasRoot = Path("/") / RootPath.relative_to("/private")
        if (
            LexicalPath.is_relative_to(AliasRoot)
            and AliasRoot.resolve(strict=True) == RootPath
        ):
            return InputPath
    raise ValueError("Review path escapes its fixed workspace roots")
