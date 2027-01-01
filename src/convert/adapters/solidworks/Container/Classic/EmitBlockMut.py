from convert.adapters.solidworks.Container.Classic.BitOutput import BitOutput
from convert.adapters.solidworks.Container.Classic.MakeSymbols import MakeSymbols
from convert.adapters.solidworks.Container.Classic.SelectCodes import SelectCodes


# each block chooses stored fixed or dynamic encoding with the original level one tie rules
def EmitBlockMut(
    Output: BitOutput,
    Payload: bytes,
    Start: int,
    Finish: int,
    Tokens: list[tuple[int, int]],
    IsFinal: bool,
) -> None:
    Symbols = tuple(MakeSymbols(Tokens))
    SizeValue, Header, Codes = SelectCodes(Symbols)
    Length = Finish - Start
    Output.WriteBitsMut(int(IsFinal), 1)
    if Length + 4 <= SizeValue:
        Output.WriteBitsMut(0, 2)
        Output.AlignMut()
        Output.Buffer.extend(Length.to_bytes(2, "little"))
        Output.Buffer.extend((65535 - Length).to_bytes(2, "little"))
        Output.Buffer.extend(Payload[Start:Finish])
        return
    Output.WriteBitsMut(2 if Header else 1, 2)
    for Value, Width in Header:
        Output.WriteBitsMut(Value, Width)
    for Symbol, Extra, Width in Symbols:
        Output.WriteBitsMut(*Codes[Symbol])
        if Width:
            Output.WriteBitsMut(Extra, Width)
