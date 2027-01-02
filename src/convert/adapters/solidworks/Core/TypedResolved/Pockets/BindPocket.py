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
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.SweepSolid import (
    HasPartStamp,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.PocketOwner import (
    PocketOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.ProvePocket import (
    ProvePocket,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.ReadPocket import ReadPocket


# the blind cutter consumes its stock even though its direct native parent is the circular profile
def BindPocket(
    Model: NativeModel, Archive: SldprtArchive, Settings: ReadOptions
) -> tuple[NativeModel, PocketOwner | None]:
    if (
        (Settings.include_brep and Settings.extract_raw_brep)
        or Model.active_configuration_id != 0
        or len(Model.sketches) != 2
        or tuple(Entry.kind for Entry in Model.operations) != ("join", "cut")
        or (
            Settings.include_brep
            and any(KCacheStation.fullmatch(Record.name) for Record in Archive.records)
        )
        or not HasPartStamp(Archive)
    ):
        return Model, None
    try:
        Bound, Owner = ReadPocket(Model, Archive)
        ProvePocket(Owner, Archive)
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Settings.strict:
            raise SldprtFormatError(
                "Generated pocket has no proven sketch and extrusion owners"
            ) from ErrorInfo
        return Model, None
    Stock, Cutter = Bound.operations
    CutProfile = Bound.sketches[1]
    Owners = {Stock.object_id: Owner.BossValue, Cutter.object_id: Owner.CutValue}
    Features = tuple(
        (
            BindDepth(Feature, Owners[Feature.object_id])
            if Feature.object_id in Owners
            else (
                ReplaceValue(Feature, dimensions=CutProfile.dimensions)
                if Feature.object_id == CutProfile.object_id
                else Feature
            )
        )
        for Feature in Bound.features
    )
    BossValue = ReplaceValue(
        BindExtrude(Stock, Owner.BossValue), creates_base_body=True
    )
    CutValue = ReplaceValue(
        BindExtrude(Cutter, Owner.CutValue),
        dependencies=(Stock.object_id, CutProfile.object_id),
    )
    return (
        ReplaceValue(Bound, features=Features, operations=(BossValue, CutValue)),
        Owner,
    )
