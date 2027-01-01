from convert import available_adapters as ListAdapters
from convert.adapters import AdapterRegistry
from tests.Convert.Commands.Discovery.ReadMatrix import ReadMatrix

# these public names bind roadmap families to adapters without guessing identifiers for absent products
KRegistered = {
    "SOLIDWORKS": "solidworks.sldprt",
    "Fusion": "fusion.f3d",
    "FreeCAD": "freecad.fcstd",
    "CATIA V5": "catia.v5",
    "Kit JSON": "interchange.json",
}


# absent endpoints and unverified routes must survive changes to the installed reader and writer inventory
def CheckMatrix() -> None:
    Registry = AdapterRegistry()
    assert Registry.introspect() == tuple(sorted(KRegistered.values()))
    assert ListAdapters() == tuple(Reader.info for Reader in Registry.readers())
    Inventory = ReadMatrix("Registered readers and writers")
    Routes = ReadMatrix("Directional route matrix")
    assert (
        Inventory.keys()
        == Routes.keys()
        == ReadMatrix("File types, versions and feature boundaries").keys()
        == KRegistered.keys() | {"NX", "Creo", "Rhino", "AutoCAD"}
    )
    for Family, Fields in Inventory.items():
        assert Routes[Family].keys() == Inventory.keys()
        if Family not in KRegistered:
            assert set(Fields.values()) == {"—"}
            assert set(Routes[Family].values()) == {"X"}
            continue
        FormatId = KRegistered[Family]
        assert Fields["Primary identifier"] == f"`{FormatId}`"
        Reader = Registry.reader(FormatId).info
        Writer = Registry.writer(FormatId).info
        for Column, Entries in (
            ("Reader aliases", Reader.aliases),
            ("Read extensions", Reader.extensions),
            ("Writer aliases", Writer.aliases),
            ("Write extensions", Writer.extensions),
        ):
            assert Fields[Column] == (
                ", ".join(f"`{Entry}`" for Entry in Entries) or "—"
            ), (Family, Column)
        Expected = {
            Target: "U" if Target in KRegistered else "X" for Target in Inventory
        }
        Expected[Family] = {"SOLIDWORKS": "B", "Fusion": "B", "Kit JSON": "S"}.get(
            Family, "U"
        )
        assert Routes[Family] == Expected
