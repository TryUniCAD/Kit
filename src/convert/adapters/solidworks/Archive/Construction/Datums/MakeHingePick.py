from convert.adapters.solidworks.Archive.Construction.Dimensions.MakePoint import (
    MakePoint,
)
from convert.adapters.solidworks.Archive.Construction.Origin.MakeOriginRef import (
    MakeOriginRef,
)
from convert.adapters.solidworks.Archive.Construction.PlanarMates.DatumTime import (
    DatumTime,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    RequireNode,
    RequireRecord,
)


# each principal pick needs an independent component and a snapshot of its actual finite plane
def MakeHingePick(
    SystemValue: PartSystem,
    DatumValue: ArchiveNode,
    AxisValue: str,
    Headers: tuple[ArchiveNode, ...],
) -> ArchiveNode:
    if (
        AxisValue not in ("y", "x")
        or SystemValue.SystemValues.PlaneValues.get(AxisValue) is not DatumValue
    ):
        raise ValueError(
            "finite hinge selection must resolve to its own Top or Right datum"
        )
    Reference = MakeOriginRef(DatumValue, SystemValue.RootValue, AxisValue)
    Identity = RequireRecord(Reference.FieldsValue["ff0"])
    PlaneId = FieldInt(Identity, "f00")
    Creation = DatumTime(Headers[0], PlaneId)
    if DatumTime(Headers[1], PlaneId) != Creation:
        raise ValueError("hinge support creation must agree across both headers")
    Reference.FieldsValue["ff0"] = {**Identity, "f08": Creation}
    Stamp = FieldInt(Headers[0].FieldsValue, "f40")
    if not 0 <= Stamp <= 0xFFFFFFFF:
        raise ValueError("hinge access stamp must fit an unsigned word")
    (Config,) = SystemValue.ConfigValues
    Datum = RequireNode(
        DatumValue.FieldsValue["f6f8"], "moDefaultRefPlnData_c"
    ).FieldsValue
    Frame = RequireRecord(Datum["f20"])
    Fields: dict[str, object] = dict.fromkeys(
        ("f6c", "has_f10", "has_f18", "f20", "f50", "f34", "f30", "f98"), 0
    )
    Fields.update(dict.fromkeys(("f74", "f78", "f7c"), -12345))
    Fields.update(
        f58=Reference,
        f68=1,
        f60=None,
        f08=Stamp - (1 << 32) if Stamp >= 1 << 31 else Stamp,
        f0c=FieldInt(Config.FieldsValue, "f08"),
        f70=FieldInt(DatumValue.FieldsValue, "f2b0"),
        f38=-1,
        fb0=Datum["b0"],
        fb8=Datum["b1"],
        fc0=Datum["b2"],
        fc8=Datum["b3"],
        fd0=dict(RequireRecord(Datum["root"])),
        fe8=dict(RequireRecord(Datum["normal"])),
        f100={**Frame, "f08": dict(RequireRecord(Frame["f08"]))},
        f188=MakePoint(),
    )
    return ArchiveNode(RuntimeClass("moPlaneRef_w", 1), Fields)
