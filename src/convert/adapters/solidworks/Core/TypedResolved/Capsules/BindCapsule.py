from dataclasses import replace as ReplaceValue

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.BindExtrude import (
    BindDepth,
    BindExtrude,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.CapsuleOwner import (
    CapsuleOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.ProveCapsule import (
    ProveCapsule,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.SweepSolid import (
    HasPartStamp,
)


# mixed sketch markers select a possible generated archive but only a successful regeneration may replace public owners
def BindCapsule(
    Model: NativeModel, Archive: SldprtArchive, Settings: ReadOptions
) -> tuple[NativeModel, CapsuleOwner | None]:
    if (
        (Settings.include_brep and Settings.extract_raw_brep)
        or Model.active_configuration_id != 0
        or len(Model.operations) != 1
        or Model.operations[0].kind != "join"
        or (
            Settings.include_brep
            and any(KCacheStation.fullmatch(Record.name) for Record in Archive.records)
        )
        or not HasPartStamp(Archive)
    ):
        return Model, None
    try:
        Owner = ProveCapsule(Model, Archive)
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Settings.strict:
            raise SldprtFormatError(
                "Generated capsule has no proven design or solid"
            ) from ErrorInfo
        return Model, None
    (Operation,) = Model.operations
    Features = tuple(
        (
            BindDepth(Feature, Owner.BossValue)
            if Feature.object_id == Operation.object_id
            else Feature
        )
        for Feature in Model.features
    )
    Updated = BindExtrude(Operation, Owner.BossValue)
    return ReplaceValue(Model, features=Features, operations=(Updated,)), Owner
