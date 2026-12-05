from dataclasses import replace as Replace
from typing import Mapping as TypeMap

from convert.adapters.solidworks.Core.Dimensions.BindBossDims import BindBossDims
from convert.adapters.solidworks.Core.Native import (
    NativeModel,
    NativeOperation,
    NativeSketch,
)
from convert.adapters.solidworks.Resolved.RectanglePart import RectanglePart
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.VectorSpace import SpaceVector


# the typed boss uses its verified sketch normal before applying the saved reverse flag
def BindBossAxis(
    Definition: ExtrudeFeature,
    Operation: NativeOperation | None,
    Sketches: TypeMap[int, NativeSketch],
) -> ExtrudeFeature:
    if (
        Operation is None
        or Operation.kind != "join"
        or Operation.profile_id is None
        or Definition.direction is not None
        or not any(
            KindValue == "extrusion-end-spec"
            for _, _, KindValue in Operation.archive_spans
        )
    ):
        return Definition
    SketchValue = Sketches.get(Operation.profile_id)
    if SketchValue is None or SketchValue.rectangle is None:
        return Definition
    Parsed = SketchValue.rectangle
    if Parsed.Boss is None or Parsed.Boss["native_feature_id"] != Operation.object_id:
        return Definition
    return Replace(Definition, direction=SpaceVector(*Parsed.Directions[2]))


# the typed history replaces sampled direction and the displayed length after identity joins
def AttachRectBoss(Model: NativeModel, Parsed: RectanglePart) -> NativeModel:
    BossValue = Parsed.Boss
    if BossValue is None:
        return Model
    FeatureKey = BossValue["native_feature_id"], BossValue["name"]
    Owners = tuple(
        ItemValue
        for ItemValue in Model.operations
        if (ItemValue.object_id, ItemValue.name) == FeatureKey
    )
    Features = tuple(
        ItemValue
        for ItemValue in Model.features
        if (ItemValue.object_id, ItemValue.name) == FeatureKey
    )
    Sketch = Parsed.Profile
    if (
        len(Owners) != 1
        or len(Features) != 1
        or not any(
            (ItemValue.object_id, ItemValue.name)
            == (Sketch.FeatureId, Sketch.NameValue)
            for ItemValue in Model.sketches
        )
    ):
        return Model
    (Owner,), (Feature,) = Owners, Features
    if Owner.kind != "join" or Owner.native_stream != Feature.native_stream:
        return Model
    Depth = BossValue["depth_display"]["dimension"]
    EndData = BossValue["end_specification"]
    DepthMm = Depth["metres"] * 1000
    Projected = BindBossDims(Feature, BossValue)
    if Projected is None:
        return Model
    SecondValue = BossValue["second_depth_display"]
    StartValue = BossValue["start_display"]
    StartMm = (
        StartValue["dimension"]["metres"]
        * 1000
        * (-1 if BossValue["start_reversed"] else 1)
        if StartValue is not None
        else None
    )
    ProfileRef = BossValue["profile_ref_offset"]
    EndStart = EndData["offset"]
    Operation = Replace(
        Owner,
        profile_id=Sketch.FeatureId,
        dependencies=(Sketch.FeatureId,),
        native_offset=BossValue["offset"],
        native_end=BossValue["end"],
        length_mm=DepthMm,
        second_length_mm=(
            SecondValue["dimension"]["metres"] * 1000
            if SecondValue is not None
            else None
        ),
        second_termination_code=(
            EndData["conditions"][1] if SecondValue is not None else None
        ),
        start_offset_mm=StartMm,
        direction_code=EndData["direction"],
        termination_code=EndData["conditions"][0],
        end_spec_offset=EndStart,
        creates_base_body=(
            Parsed.IsTerminalBaseBoss
            and len(Model.operations) == 1
            and any(ItemValue.rectangle is Parsed for ItemValue in Model.sketches)
        ),
        archive_spans=(
            (ProfileRef, 2, "operation-profile-reference"),
            (
                EndStart,
                EndData["depth_dimension_offset"] - EndStart,
                "extrusion-end-spec",
            ),
            (Depth["value_offset"], 8, "extrusion-depth-scalar"),
            *(
                (
                    (
                        SecondValue["dimension"]["value_offset"],
                        8,
                        "extrusion-second-depth-scalar",
                    ),
                )
                if SecondValue is not None
                else ()
            ),
        ),
    )

    return Replace(
        Model,
        operations=tuple(
            Operation if ItemValue is Owner else ItemValue
            for ItemValue in Model.operations
        ),
        features=tuple(
            Projected if ItemValue is Feature else ItemValue
            for ItemValue in Model.features
        ),
    )
