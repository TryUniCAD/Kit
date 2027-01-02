from struct import pack_into as PackInto

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KDisplayListsStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing


# separately authored model extents keep sheet positions independent of the model coordinate frame
def MakeViewPair(CenterX: float, CenterY: float, Scale: float) -> bytes:
    Record = bytearray(416)
    PackInto("<4d", Record, 0, CenterX, CenterY, 0.0, 1.0)
    PackInto(
        "<4d",
        Record,
        37,
        CenterX - 0.031,
        CenterY - 0.022,
        CenterX + 0.031,
        CenterY + 0.022,
    )
    PackInto(
        "<9d", Record, 135, 0.005, 0.015, -0.01, 0.04, 0.02, 0.0, -0.03, 0.01, -0.02
    )
    PackInto("<4d", Record, 384, CenterX, CenterY, 0.0, Scale)
    return bytes(Record)


# reordering just the model list separates the saved view owners from keyword and numeric order
def PlaceDrawing(CaseName: str, Display: bytes, Order: tuple[int, ...] = ()) -> bytes:
    Payload = ReadDrawing(CaseName)
    Streams = SldprtArchive.from_bytes(Payload).streams
    Streams[KDisplayListsStream] = Display
    if Order:
        ModelRows = {
            ModelView.NameValue: (
                f"{ModelView.Description}@{ModelView.ConfigId}@{ModelView.IndexedPath}"
                f"@{ModelView.NameValue}@{Sheet.NameValue}"
            )
            for Sheet in InspectSheets(Payload).Sheets
            for ModelView in Sheet.Views
        }
        Ordered = tuple(ModelRows[f"Drawing View{Index}"] for Index in Order)
        assert len(Ordered) == len(ModelRows) == len(set(Ordered))
        Information = ParseXml(Streams[KInformationStream])
        (Entry,) = Information.findall(
            "propertySection/property[@name='SW-Config-Model-View-Sheet-List']"
        )
        (Field,) = Entry
        setattr(Field, "text", f"{len(Ordered)}:@@" + "@@".join(Ordered))
        Streams[KInformationStream] = EncodeNativeXml(Information)
    return BuildSldprt(Streams, Template=Payload)
