from pathlib import Path as FilePath
from sys import argv as ArgValues

from convert import convert as ConvertFile


# a fresh sdk process exercises the public conversion entry point and real destination
def RunAttrSdk(Source: FilePath, Target: FilePath, FormatId: str) -> None:
    _ = ConvertFile(
        Source,
        Target,
        source_format="interchange.json",
        destination_format=FormatId,
        overwrite=True,
        allow_carrier=False,
    )


if __name__ == "__main__":
    RunAttrSdk(FilePath(ArgValues[1]), FilePath(ArgValues[2]), ArgValues[3])
