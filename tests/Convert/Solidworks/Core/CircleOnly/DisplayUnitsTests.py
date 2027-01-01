from pytest import mark as TestMark

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.api.ApiOpen import OpenDocument
from tests.Convert.Solidworks.Core.CircleOnly.Samples import ReadCircleInput

# matching preference names cannot establish the identity of a foreign property section
KOwner = b'fmtid="{D5CDD505-2E9C-101B-9397-08002B2CF9AE}"'

# changing the linear unit alone must never imply a matching unit system
KLinear = b'<property name="SW_UnitsLinear" pid="22"><vt:i4>0</vt:i4></property>'

# decimal places have meaning only when the document uses decimal display
KMode = b'<property name="SW_UnitsLinearDecimalDisplay" pid="23"><vt:i4>1</vt:i4></property>'

# explicit zero precision must remain distinguishable from unavailable precision
KPlaces = (
    b'<property name="SW_UnitsLinearDecimalPlaces" pid="24"><vt:i4>2</vt:i4></property>'
)

# the selected system can disagree with the individual unit settings
KSystem = b'<property name="SW_UnitSystem" pid="21"><vt:i4>5</vt:i4></property>'

# missing or ambiguous mass evidence must prevent system identification
KMass = b'<property name="SW_UnitsMassPropMass" pid="37"><vt:i4>2</vt:i4></property>'


# each public display field must survive exactly when its own evidence remains sound
@TestMark.parametrize(
    ("Before", "After", "LengthUnit", "Places", "System"),
    (
        (KPlaces, KPlaces.replace(b">2<", b">0<"), "mm", 0, "MMGS"),
        (KPlaces, KPlaces.replace(b">2<", b">10<"), "mm", None, "MMGS"),
        (KPlaces, KPlaces.replace(b"vt:i4", b"vt:lpstr"), "mm", None, "MMGS"),
        (KPlaces, KPlaces * 2, "mm", None, "MMGS"),
        (KPlaces, b"", "mm", None, "MMGS"),
        (KMode, KMode.replace(b">1<", b">0<"), "mm", None, "MMGS"),
        (KMode, b"", "mm", None, "MMGS"),
        (KSystem, KSystem.replace(b">5<", b">3<"), "mm", 2, None),
        (KSystem, KSystem * 2, "mm", 2, None),
        (KMass, KMass.replace(b">2<", b">4<"), "mm", 2, None),
        (KMass, KMass.replace(b"vt:i4", b"vt:lpstr"), "mm", 2, None),
        (KMass, KMass.replace(b">2<", b">2<extra/><"), "mm", 2, None),
        (KMass, KMass * 2, "mm", 2, None),
        (KMass, KMass.replace(b'pid="37"', b'pid="21"'), "mm", 2, None),
        (KMass, KMass.replace(b'pid="37"', b'pid="24"'), "mm", None, None),
        (KPlaces, KPlaces.replace(b'pid="24"', b'pid="99"'), "mm", None, "MMGS"),
        (KMass, b"", "mm", 2, None),
        (KLinear, KLinear.replace(b">0<", b">3<"), "in", 2, None),
        (KLinear, KLinear * 2, None, None, None),
        (KOwner, KOwner.replace(b"D5CD", b"ABCD"), None, None, None),
        (KOwner, b"", None, None, None),
    ),
)
def CheckDisplay(
    Before: bytes,
    After: bytes,
    LengthUnit: str | None,
    Places: int | None,
    System: str | None,
) -> None:
    Source = ReadCircleInput("baseline-a")
    Streams = SldprtArchive.from_bytes(Source).streams
    StreamName = "docProps/ISolidWorksInformation.xml"
    assert Streams[StreamName].count(Before) == 1
    Streams[StreamName] = Streams[StreamName].replace(Before, After)
    Document = OpenDocument(
        BuildSldprt(Streams, Template=Source),
        SourceFormat=KPartFormatId,
        IncludeBrep=False,
        IncludeTess=False,
        StrictMode=True,
    )
    assert Document.units == "mm"
    for KeyName, Expected in (
        ("source_display_units", LengthUnit),
        ("source_display_decimal_places", Places),
        ("source_display_unit_system", System),
    ):
        if Expected is None:
            assert KeyName not in Document.metadata
        else:
            assert type(Document.metadata[KeyName]) is type(Expected)
            assert Document.metadata[KeyName] == Expected


# an unverified section must not cause rounded inch text to become the physical millimetre value
@TestMark.parametrize("Owner", (b"", KOwner.replace(b"D5CD", b"ABCD")))
def CheckInchOwner(Owner: bytes) -> None:
    Source = ReadCircleInput("units-inch")
    Streams = SldprtArchive.from_bytes(Source).streams
    StreamName = "docProps/ISolidWorksInformation.xml"
    assert Streams[StreamName].count(KOwner) == 1
    Streams[StreamName] = Streams[StreamName].replace(KOwner, Owner)
    Document = OpenDocument(
        BuildSldprt(Streams, Template=Source),
        SourceFormat=KPartFormatId,
        StrictMode=True,
    )
    assert not any(
        KeyName.startswith("source_display_") for KeyName in Document.metadata
    )
    (Diameter,) = (
        Value for Value in Document.parameters if Value.name == "diameter_mm"
    )
    assert Diameter.attributes["source_text"] == "<MOD-DIAM>0.39"
    assert Diameter.attributes["native_value"] == 0.01
    assert Diameter.value.value == 10.0 and Diameter.value.unit == "mm"
