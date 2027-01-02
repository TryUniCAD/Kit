from hashlib import sha256 as HashBytes
from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.CheckSheetRoot import CheckSheetRoot
from convert.adapters.solidworks.SheetInventory.ReadSheetList import ReadSheetList
from convert.adapters.solidworks.SheetInventory.SheetInventory import SheetInventory
from convert.adapters.solidworks.SheetInventory.SheetProps import ReadSheetProps
from convert.adapters.solidworks.SheetInventory.SheetXml import ReadSheetXml


# an explicit inspection result keeps saved sheet references separate from resolved geometry and editable documents
def InspectSheets(Payload: bytes) -> SheetInventory:
    return OpenInventory(Payload)[1]


# one bounded parse binds sheet properties and any optional directory check to the same bytes
def OpenInventory(Payload: bytes) -> tuple[SldprtArchive, SheetInventory]:
    Archive, Inventory, _ = ReadInventory(Payload)
    return Archive, Inventory


# note inspection needs the same validated keyword tree without reparsing or changing sheet results
def ReadInventory(Payload: bytes) -> tuple[SldprtArchive, SheetInventory, Element]:
    if type(Payload) is not bytes:
        raise TypeError("drawing inspection requires immutable bytes")
    Archive = SldprtArchive.FromBytes(Payload, SizeLimit=128 * 1024 * 1024)
    CheckSheetRoot(Archive)
    Keywords = ReadSheetXml(Archive.Require(KeywordsStream), Keywords=True)
    Information = ReadSheetXml(Archive.Require(KInformationStream), Keywords=False)
    Props = ReadSheetProps(Information)
    Sheets = ReadSheetList(Keywords, Props)
    Inventory = SheetInventory(
        HashBytes(Payload).hexdigest(), Props["SW-Sheet Name"], Sheets
    )
    return Archive, Inventory, Keywords
