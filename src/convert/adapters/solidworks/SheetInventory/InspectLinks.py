from convert.adapters.solidworks.SheetInventory.DrawingLinks import DrawingLinks
from convert.adapters.solidworks.SheetInventory.InspectSheets import OpenInventory
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.ModelPathKey import (
    KPathLetters,
    ModelPathKey,
)
from convert.adapters.solidworks.SheetInventory.PartDirectory import PartDirectory
from convert.adapters.solidworks.SheetInventory.SavedPart import SavedPart


# the header lists parts once while the independent sheet indexes can reference each part many times
def InspectLinks(Payload: bytes) -> DrawingLinks:
    Archive, Inventory = OpenInventory(Payload)
    Directory = PartDirectory(Archive.Require("Header2"))
    Owners: dict[str, list[LinkedView]] = {KeyValue: [] for KeyValue in Directory}
    for Sheet in Inventory.Sheets:
        for ModelView in Sheet.Views:
            KeyValue = ModelPathKey(ModelView.IndexedPath)
            if (
                ModelView.ModelPath.translate(KPathLetters)
                != KeyValue.rsplit("\\", 1)[-1]
            ):
                raise ValueError(
                    "drawing model name disagrees with the saved part path"
                )
            if KeyValue not in Owners:
                raise ValueError("drawing view references an unlisted part")
            Owners[KeyValue].append(
                LinkedView(Sheet.SheetId, Sheet.NameValue, ModelView)
            )
    if not all(Owners.values()):
        raise ValueError("drawing lists a part without a saved view")
    return DrawingLinks(
        Inventory,
        tuple(
            SavedPart(Entry.PathValue, Entry.NameValue, tuple(Owners[KeyValue]))
            for KeyValue, Entry in Directory.items()
        ),
    )
