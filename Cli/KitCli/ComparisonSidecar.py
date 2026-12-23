from json import JSONDecodeError as JsonError, loads as LoadJson
from pathlib import Path as FilePath


# implicit discovery may omit only bounded untyped receipts and summaries beside decoded exports
def IsSidecar(JsonPath: FilePath) -> bool:
    if JsonPath.name not in ("receipt.json", "summary.json") or JsonPath.is_symlink():
        return False
    with JsonPath.open("rb") as SourceFile:
        Content = SourceFile.read(1024 * 1024 + 1)
    if len(Content) > 1024 * 1024:
        return False
    try:
        Record: object = LoadJson(Content)
    except (JsonError, UnicodeDecodeError, RecursionError):
        return False
    return isinstance(Record, dict) and "$type" not in Record
