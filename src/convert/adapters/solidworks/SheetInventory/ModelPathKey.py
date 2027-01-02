from pathlib import PureWindowsPath
from string import ascii_lowercase as LowerLetters, ascii_uppercase as UpperLetters

from convert.adapters.solidworks.Container.Format import KPartSuffix

# only ascii case variations are admitted so distinct unicode names cannot collapse into one file
KPathLetters = str.maketrans(UpperLetters, LowerLetters)


# absolute lexical keys retain directory ownership without looking up any file on the host
def ModelPathKey(PathValue: str) -> str:
    Spelling = PathValue.replace("/", "\\")
    Target = PureWindowsPath(Spelling)
    if (
        not Target.is_absolute()
        or len(Target.drive) != 2
        or Target.drive[0] not in UpperLetters + LowerLetters
        or Target.suffix.translate(KPathLetters) != KPartSuffix
        or str(Target) != Spelling
        or any(PartValue.endswith((" ", ".")) for PartValue in Target.parts[1:])
        or any(ord(Letter) < 32 or Letter in '<>:"|?*' for Letter in Spelling[2:])
    ):
        raise ValueError("drawing model requires an absolute saved part path")
    return Spelling.translate(KPathLetters)
