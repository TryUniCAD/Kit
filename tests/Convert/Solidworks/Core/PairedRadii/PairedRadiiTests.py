from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.RadiusLabel import (
    RadiusLabel,
)
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Resolved.ReadResolvedMut import ReadResolvedMut
from convert.adapters.solidworks.Archive.Resolved.ResolvedGraph import ResolvedGraph
from convert.adapters.solidworks.Archive.Resolved.WriteResolMut import WriteResolMut
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from tests.Convert.Solidworks.Core.PairedRadii.PairOwners import AssertPair
from tests.Convert.Solidworks.Core.PairedRadii.PairSource import (
    EmitPair,
    KInner,
    KLabels,
    KOuter,
    PairNames,
    StartPair,
)


# the reader must reconstruct every shared handle without access to the original writer objects
def ReadPair(Folder: FilePath, Identifiers: tuple[int, ...]) -> ResolvedGraph:
    _, _, _, NextValue, FirstLabel = Identifiers
    Header = ReadHeaderGraph((Folder / "Header").read_bytes(), 19000)
    assert Header.FieldsValue["f08"] == NextValue
    Manager = ReadCmgrMut((Folder / "Manager").read_bytes(), 19000)
    Current = RequireNative(
        Manager.RootValue.FieldsValue["f360"], "moPartConfiguration_c"
    )
    assert Current is Manager.RootValue.FieldsValue["f368"]
    assert Current.FieldsValue["f85c"] == NextValue - 1
    Config = ReadConfigMut((Folder / "Config").read_bytes(), 19000, Header)
    assert Config.RootValue.FieldsValue["fd44#wire"] == FirstLabel + 2
    Context = MakeLinkContext(Config, Manager)
    assert Context["cmgr_f658"] == 0
    Payload = (Folder / "Resolved").read_bytes()
    Graph = ReadResolvedMut(Payload, 19000, Config.MapValue, Context)
    assert Graph.MapBase == Config.MapValue.CounterValue and Graph.ExtraFields is None
    for Report in (Manager.ReportValue, Config.ReportValue, Graph.ReportValue):
        assert Report["completed"] and Report["missing_schemas"] == ()
    Rebuilt, _ = WriteResolMut(Graph.RootsValue, None, 19000, Config.MapValue, Context)
    assert Rebuilt == Payload
    with ExpectError(BodyUnsupported, match="trailing bytes"):
        _ = ReadResolvedMut(Payload + b"\x00", 19000, Config.MapValue, Context)
    return Graph


# the same outer and inner drivers must survive both display orders on a profile without a boss
@TestMark.parametrize("InnerFirst", (True, False))
def TestPairStreams(TmpPath: FilePath, InnerFirst: bool) -> None:
    Script = FilePath(__file__).with_name("PairSource.py")
    Order = "inner" if InnerFirst else "outer"
    Outcome = RunProcess(
        (PythonExe, "-B", str(Script), Order),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    assert Outcome.returncode == 0, Outcome.stderr
    Identifiers = tuple(int(Value) for Value in Outcome.stdout.split())
    ProfileId, OuterId, InnerId, NextValue, FirstLabel = Identifiers
    assert ProfileId < OuterId < InnerId < NextValue
    Graph = ReadPair(TmpPath, Identifiers)
    assert len(Graph.RootsValue) == 18
    Plane = RequireNative(Graph.RootsValue[13], "moRefPlane_c")
    Profile = RequireNative(Graph.RootsValue[-1], "moProfileFeature_c")
    assert NativeNodeId(Profile) == ProfileId
    assert ReadNativeName(Profile) == PairNames().SketchName
    Reference = RequireNative(Profile.FieldsValue["pd_f78"], "moCompRefPlane_c")
    assert NativeRecord(Reference.FieldsValue["ff0"])["f00"] == NativeNodeId(Plane)
    Sketch = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch")
    AssertPair(Sketch, (OuterId, InnerId), InnerFirst, FirstLabel)


# rejected geometry or a failing second display must leave the next real emission unchanged
@TestMark.parametrize(
    ("Outer", "Inner", "Second"),
    (
        (KInner, KOuter, KLabels[1]),
        (KOuter, KOuter, KLabels[1]),
        (KOuter, CircleInput((0.125, -0.02), KInner.RadiusValue, 19000), KLabels[1]),
        (KOuter, CircleInput(KOuter.CenterValue, 0.03125, 19000), KLabels[1]),
        (
            CircleInput((2.0**53, 0.0), 5.5, 19000),
            CircleInput((2.0**53, 0.0), 2.5, 19000),
            KLabels[1],
        ),
        (KOuter, CircleInput(KOuter.CenterValue, 1e-8, 19000), KLabels[1]),
        (KOuter, KInner, RadiusLabel(" rimRADIUS ", (0.25, 0.03), 0)),
        (KOuter, KInner, RadiusLabel("LateRadius", (1e200, 0.1), 0)),
    ),
    ids=(
        "reversed",
        "equal",
        "centre",
        "collapsed-seams",
        "displaced-seams",
        "inactive-placement",
        "duplicate-name",
        "late-display",
    ),
)
def TestPairRefusal(
    Outer: CircleInput, Inner: CircleInput, Second: RadiusLabel
) -> None:
    Recipe, System, Allocator = StartPair()
    Before = (
        Allocator.CounterValue,
        dict(Allocator.Allocations),
        System.RootValue.FieldsValue["fd44"],
    )
    with ExpectError(ValueError):
        _ = EmitPair(Recipe, System, Allocator, Outer, Inner, (KLabels[0], Second))
    assert Before == (
        Allocator.CounterValue,
        Allocator.Allocations,
        System.RootValue.FieldsValue["fd44"],
    )
    assert EmitPair(Recipe, System, Allocator) == EmitPair(*StartPair())


# the last valid header counter must survive serialization while exhaustion cannot consume partial sketch identities
def TestPairLimit() -> None:
    _, _, BaseIds = StartPair()
    FirstId = 0x7FFFFFFF - BaseIds.NextValue - 3
    Streams, _ = EmitPair(*StartPair(FirstId - 1))
    Header = ReadHeaderGraph(Streams["Header"], 19000)
    assert Header.FieldsValue["f08"] == 0x7FFFFFFE
    Recipe, System, Allocator = StartPair(FirstId)
    Before = dict(Allocator.Allocations)
    Counter = Allocator.CounterValue
    Annotation = System.RootValue.FieldsValue["fd44"]
    with ExpectError(ValueError, match="persistent id space exhausted"):
        _ = EmitPair(Recipe, System, Allocator)
    assert Allocator.CounterValue == Counter and Allocator.Allocations == Before
    assert System.RootValue.FieldsValue["fd44"] == Annotation
