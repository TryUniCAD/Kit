from convert.adapters.solidworks.Assembly.Assembly import DecodeNativeAsm, NativeAsm
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)


# the reader currently resolves the first saved component tree and cannot relabel its mates for another configuration
def ReadSavedRoot(
    Archive: SldprtArchive, Requested: str | None, IncludeTess: bool
) -> NativeAsm:
    Native = DecodeNativeAsm(Archive, include_tessellation=IncludeTess)
    if not Requested:
        return Native
    (RootValue,) = (
        Entry
        for Entry in Native.definitions
        if Entry.object_id == Native.root_definition_id
    )
    Selected = RootValue.configuration_name or Native.configurations[0].name
    if RootValue.document_type != "ASSEMBLY" or Selected != Requested:
        raise SldprtFormatError(
            f"assembly configuration {Requested!r} does not match the saved root"
        )
    return Native
