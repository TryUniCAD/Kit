from pathlib import PureWindowsPath

from convert.adapters.solidworks.Container.Format import KPartSuffix, KAsmSuffix
from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId


# ownership comes from explicit sheet and view names because keyword and model lists differ in order
def ReadViewIndex(TextValue: str) -> dict[tuple[str, str], tuple[str, int, str]]:
    if TextValue == "0:":
        return {}
    CountText, Delimiter, Details = TextValue.partition(":@@")
    if not Delimiter:
        raise ValueError("drawing view index has no count")
    Result: dict[tuple[str, str], tuple[str, int, str]] = {}
    for Group in Details.split("@@"):
        Fields = Group.split("@")
        if len(Fields) % 5 or not all(Fields):
            raise ValueError("drawing view index is incomplete")
        for Offset in range(0, len(Fields), 5):
            Configuration, ConfigText, SavedPath, ViewName, SheetName = Fields[
                Offset : Offset + 5
            ]
            Owner = SheetName, ViewName
            if Owner in Result or PureWindowsPath(SavedPath).suffix.casefold() not in (
                KPartSuffix,
                KAsmSuffix,
            ):
                raise ValueError("drawing view index has no unique model reference")
            Result[Owner] = Configuration, ReadPropId(ConfigText), SavedPath
    if str(len(Result)) != CountText:
        raise ValueError("drawing view count disagrees with the model list")
    return Result
