from dataclasses import dataclass as DataClass
from math import nextafter as NextFloat
from pathlib import Path as FilePath
from sys import argv as Arguments

from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Cmgr.WriteCmgrMut import WriteCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.WriteConfigMut import WriteConfigMut
from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Configuration.SetCfgStampMut import (
    SetCfgStampMut,
)
from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.MakeRingPairMut import (
    MakeRingPairMut,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.RadiusLabel import (
    RadiusLabel,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartBaseMut import (
    MakePartBaseMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartHeaders import (
    MakePartHeaders,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Header.WriteHeaderGraph import WriteHeadGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Resolved.WriteResolMut import WriteResolMut
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# ordinary document identity lets the profile use production headers without constructing an extrusion
@DataClass(frozen=True, slots=True)
class PairNames:
    NameValue: str = "TwoRadii"
    ConfigName: str = "Default"
    PlaneName: str = "Front Plane"
    AxisValue: str = "z"
    SketchName: str = "Concentric"
    FeatureName: str = "Concentric"


# translating this seam loses a bit of the authored radius in the stored coordinate
KOuter = CircleInput((0.125, -0.0625), NextFloat(0.03125, 1.0), 19000)

# a distinct inner seam must retain the shared centre and its own parameter
KInner = CircleInput(KOuter.CenterValue, 0.0078125, 19000)

# independent text placements expose any radius display bound by list position
KLabels = (
    RadiusLabel("RimRadius", (0.18, -0.03), 0),
    RadiusLabel("BoreRadius", (0.11, -0.08), 1),
)


# each emission starts with its own real configuration and document allocation state
def StartPair(FirstId: int = 0) -> tuple[PartBuildInput, PartSystem, PersistentIds]:
    Names = PairNames()
    Recipe = MakePartRecipe(Names, 1795164617)
    Allocator = PersistentIds(FirstId)
    return Recipe, MakePartBaseMut(Recipe, Names, Allocator), Allocator


# resolved graph indices depend on the exact configuration map and the separate manager flags
def PairStreams(
    Recipe: PartBuildInput,
    System: PartSystem,
    Allocator: PersistentIds,
    Profile: ArchiveNode,
) -> dict[str, bytes]:
    SetCfgStampMut(System.ConfigValues[0], Allocator)
    Header, _, _ = MakePartHeaders(System, Recipe, Allocator)
    ConfigBytes, Config = WriteConfigMut(System.RootValue, 19000, Header)
    Manager = WriteCmgrMut(System.ManagerValue, 19000)
    Context = MakeLinkContext(Config, ReadCmgrMut(Manager, 19000))
    Resolved, _ = WriteResolMut(
        (*System.FeatureValues, Profile), None, 19000, Config.MapValue, Context
    )
    return {
        "Header": WriteHeadGraph(Header, 19000),
        "Manager": Manager,
        "Config": ConfigBytes,
        "Resolved": Resolved,
    }


# the reader needs independent evidence of the original persistent owners after the writer exits
def EmitPair(
    Recipe: PartBuildInput,
    System: PartSystem,
    Allocator: PersistentIds,
    Outer: CircleInput = KOuter,
    Inner: CircleInput = KInner,
    Labels: tuple[RadiusLabel, RadiusLabel] = KLabels,
    *,
    InnerFirst: bool = False,
) -> tuple[dict[str, bytes], tuple[int, ...]]:
    FirstLabel = FieldInt(System.RootValue.FieldsValue, "fd44")
    Profile = MakeRingPairMut(
        PairNames().SketchName,
        System.RootValue,
        System.SystemValues.PlaneValues["z"],
        Outer,
        Inner,
        Labels,
        Recipe.TargetValue,
        Allocator,
        DesignIntent=Recipe.DesignIntent,
        InnerFirst=InnerFirst,
    )
    Sketch = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch")
    Values = NativeRows(NativeRecord(Sketch.FieldsValue["dims"])["val_g1"])
    Owners = (
        Allocator.Allocations[Profile, "f08"],
        *(
            Allocator.Allocations[RequireNative(Entry["d"], "sgCircleDim"), "f50"]
            for Entry in Values
        ),
        Allocator.NextValue,
        FirstLabel,
    )
    return PairStreams(Recipe, System, Allocator, Profile), Owners


# the parent process receives only persisted streams and the original allocator identities
def StorePair() -> None:
    Streams, Identifiers = EmitPair(*StartPair(), InnerFirst=Arguments[1] == "inner")
    for Filename, Payload in Streams.items():
        _ = FilePath(Filename).write_bytes(Payload)
    print(*Identifiers)


if __name__ == "__main__":
    StorePair()
