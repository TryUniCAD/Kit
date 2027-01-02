from convert.adapters.solidworks.Core.Properties.ReadPropId import ReadPropId


# keyword iteration can start at the current sheet instead of the first named sheet
def CheckSheetNames(Props: dict[str, str], PaperNames: set[str]) -> dict[str, int]:
    Names = Props["SW-All Sheet Names"].split("@")
    if Names.pop() != "" or not all(Entry.strip() for Entry in Names):
        raise ValueError("invalid drawing sheet name list")
    if (
        len({Entry.casefold() for Entry in Names}) != len(Names)
        or set(Names) != PaperNames
    ):
        raise ValueError("drawing sheet names disagree with paper rows")
    Position = ReadPropId(Props["SW-Current Sheet"])
    if not 1 <= Position <= len(Names) or str(len(Names)) != Props["SW-Total Sheets"]:
        raise ValueError("drawing sheet counts disagree")
    if Names[Position - 1] != Props["SW-Sheet Name"]:
        raise ValueError("drawing current sheet name disagrees with its index")
    return {NameValue: Index for Index, NameValue in enumerate(Names, start=1)}
