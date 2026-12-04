from pathlib import Path as FilePath
from typing import cast as CastType


# offline batch artifacts must carry the same neutral bytes as an isolated decode
def AssertOutput(
    BatchPath: FilePath, Result: dict[str, object], Single: FilePath
) -> None:
    Assets = Result["assets"]
    assert isinstance(Assets, list)
    (Entry,) = CastType(list[object], Assets)
    assert isinstance(Entry, dict)
    Directory = CastType(dict[str, object], Entry)["directory"]
    assert isinstance(Directory, str)
    Decoded = BatchPath / Directory
    assert {Value.name for Value in BatchPath.iterdir()} == {
        "summary.json",
        Decoded.name,
    }
    assert {Value.name for Value in Decoded.iterdir()} == {
        "document.json",
        "receipt.json",
    }
    assert (Decoded / "document.json").read_bytes() == (
        Single / "document.json"
    ).read_bytes()
    assert Result["portable_complete"] is False
