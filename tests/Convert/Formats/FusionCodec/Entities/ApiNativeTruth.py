from json import loads as LoadJson
from pathlib import Path as FilePath

from convert.Formats.Fusion.DocumentCodec.Values.ReadObjects import (
    ReadObject,
    ReadSeries,
    ReadString,
)


# native public observations keep fixture comparisons independent from the production wire schema
def ReadApiTruth(FileName: str) -> tuple[str, tuple[tuple[str, str, str], ...]]:
    Source = (
        FilePath(__file__).resolve().parents[5]
        / "re/CadCampaign20261204/FusionAttributes/NativeObservations.json"
    )
    Entries = ReadSeries(ReadObject(LoadJson(Source.read_bytes()))["cases"])
    Matches = [
        ReadObject(Entry)
        for Entry in Entries
        if ReadString(ReadObject(Entry)["id"]) + ".f3d" == FileName
    ]
    if len(Matches) != 1:
        raise ValueError("Expected one native API observation")
    CaseValue = Matches[0]
    if CaseValue["status"] != "completed":
        raise ValueError("Native API observation did not complete")
    NativeValues: list[tuple[str, str, str]] = []
    OwnerLists = [CaseValue["attributes_reopened"]]
    OwnerLists.extend(
        ReadObject(CaseValue.get("additional_owner_attributes_reopened", {})).values()
    )
    for OwnerList in OwnerLists:
        for Attribute in ReadSeries(OwnerList):
            Fields = ReadObject(Attribute)
            NativeValues.append(
                (
                    ReadString(Fields["group"]),
                    ReadString(Fields["name"]),
                    ReadString(Fields["value"]),
                )
            )
    Archive = ReadObject(CaseValue["archive"])
    return ReadString(Archive["sha256"]), tuple(sorted(NativeValues))
