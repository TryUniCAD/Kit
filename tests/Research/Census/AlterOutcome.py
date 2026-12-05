from typing import cast as CastData


# corpus mutations distinguish qualified diagnostic refinements from source changes and strict promotion
def AlterOutcomeMut(
    ChangedMut: dict[str, object], CaseName: str, AssetPath: str
) -> None:
    AssetsMut = CastData(list[dict[str, object]], ChangedMut["assets"])
    ObserveMut = CastData(dict[str, object], ChangedMut["observation"])
    if CaseName == "missing":
        ChangedMut["assets"] = AssetsMut[1:]
    elif CaseName == "improved":
        AssetEntryMut = next(
            Entry for Entry in AssetsMut if Entry["outcome"] == "rejected"
        )
        _ = AssetEntryMut.pop("reason")
        AssetEntryMut.update(
            outcome="decoded", reader_mode="strict", strict_rejection=None
        )
    elif CaseName in {"diagnostic", "bytes", "mode"}:
        AssetEntryMut = next(Entry for Entry in AssetsMut if Entry["path"] == AssetPath)
        if CaseName == "diagnostic":
            AssetEntryMut["strict_rejection"] = "Unexpected diagnostic"
        elif CaseName == "bytes":
            AssetEntryMut["sha256"] = "0" * 64
        else:
            AssetEntryMut.update(reader_mode="strict", strict_rejection=None)
    elif CaseName == "duplicate":
        AssetsMut.append(AssetsMut[0])
    elif CaseName == "corpus":
        ObserveMut["corpus_revision"] = "0" * 40
    else:
        ObserveMut["manifest_sha256"] = "0" * 64
