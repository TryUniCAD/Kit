from typing import Any as AnyValue


# corpus mutations distinguish qualified diagnostic refinements from source changes and strict promotion
def AlterOutcomeMut(
    ChangedMut: dict[str, AnyValue], CaseName: str, AssetPath: str
) -> None:
    if CaseName == "missing":
        ChangedMut["assets"] = ChangedMut["assets"][1:]
    elif CaseName == "improved":
        AssetEntry = next(
            Entry for Entry in ChangedMut["assets"] if Entry["outcome"] == "rejected"
        )
        AssetEntry.pop("reason")
        AssetEntry.update(
            outcome="decoded", reader_mode="strict", strict_rejection=None
        )
    elif CaseName in {"diagnostic", "bytes", "mode"}:
        AssetEntry = next(
            Entry for Entry in ChangedMut["assets"] if Entry["path"] == AssetPath
        )
        if CaseName == "diagnostic":
            AssetEntry["strict_rejection"] = "Unexpected diagnostic"
        elif CaseName == "bytes":
            AssetEntry["sha256"] = "0" * 64
        else:
            AssetEntry.update(reader_mode="strict", strict_rejection=None)
    elif CaseName == "duplicate":
        ChangedMut["assets"].append(ChangedMut["assets"][0])
    elif CaseName == "corpus":
        ChangedMut["observation"]["corpus_revision"] = "0" * 40
    else:
        ChangedMut["observation"]["manifest_sha256"] = "0" * 64
