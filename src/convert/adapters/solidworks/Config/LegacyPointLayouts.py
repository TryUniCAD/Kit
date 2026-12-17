from dataclasses import replace as ReplaceData
from struct import pack as PackValue

from convert.adapters.solidworks.Config.RootEntry import EntryStop, FindEntry
from convert.adapters.solidworks.Config.RootLayout import KRootClass, LoadPartLayouts
from convert.adapters.solidworks.Container.Archive import ArchiveError, ReadTag
from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.ArchiveCursor import FieldCursor

# these compact component and density layouts are selected by the configuration root
KLegacyPointGeneration = 10000


# a declaration can bound an opaque visual body only when it occurs once in the lane
def FindDeclaration(DataValue: bytes, ClassName: str) -> tuple[int, int]:
    NameValue = ClassName.encode("ascii")
    Declaration = PackValue("<3H", 0xFFFF, 1, len(NameValue)) + NameValue
    Offset = DataValue.find(Declaration)
    if Offset < 0 or DataValue.find(Declaration, Offset + len(Declaration)) >= 0:
        raise ArchiveError(f"unbound configuration declaration {ClassName}")
    return Offset, Offset + len(Declaration)


# the root walk proves the unit component class slot used by subsequent sketch handles
def LegacyUnitEntry(DataValue: bytes) -> EntryStop:
    RootTag = ReadTag(DataValue, 0)
    _, _, Generation = FieldCursor(DataValue, RootTag.size).ReadInts("<3I")
    RequireArch(Generation, KLegacyPointGeneration, "legacy configuration generation")
    _, VisualBody = FindDeclaration(DataValue, "moVisualProperties_c")
    UnitsOffset, _ = FindDeclaration(DataValue, "moUnitsTable_c")
    if UnitsOffset <= VisualBody:
        raise ArchiveError("legacy visual properties precede the units table")
    Prefix = LoadPartLayouts().Prefix
    RootLayout = Prefix[KRootClass]
    Visual = Prefix["moVisualProperties_c"]
    Density = Prefix["moDensityUnits_c"]
    Layouts = ReplaceData(
        Prefix,
        classes={
            **Prefix.classes,
            KRootClass: ReplaceData(
                RootLayout,
                variable_runs={
                    "lead": (
                        ReplaceData(
                            RootLayout.variable_runs["lead"][0],
                            values=(KLegacyPointGeneration,),
                        ),
                    ),
                    "0": RootLayout.variable_runs["0"],
                },
            ),
            Visual.name: ReplaceData(
                Visual,
                runs={"leaf": UnitsOffset - VisualBody},
                variable_runs={},
            ),
            Density.name: ReplaceData(
                Density,
                child_slots=("moLengthUserUnits_c",),
                runs={"lead": 67, "0": 6},
                variable_runs={},
            ),
        },
    )
    return FindEntry(
        DataValue, Layouts, "moUnitComponent_c", Generation=KLegacyPointGeneration
    )
