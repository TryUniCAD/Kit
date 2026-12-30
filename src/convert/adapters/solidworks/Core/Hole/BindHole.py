# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from dataclasses import replace as Replace
from math import isclose as IsClose

from convert.adapters.solidworks.Container.Format import KResolvedFeaturesStream
from convert.adapters.solidworks.Archive.Maps.MapSnapshot import MapSnapshot
from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Hole.HoleMap import HoleMap
from convert.adapters.solidworks.Core.Hole.ReadHoleDims import CircleScalar, DepthScalar
from convert.adapters.solidworks.Core.Inch.BindInch import BindInch
from convert.adapters.solidworks.Core.Inch.InchDecimal import InchDecimal
from convert.adapters.solidworks.Core.Native import (
    NativeFeature,
    NativeModel,
    NativeOperation,
)
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay


# child records can contain the actual dimensional declarations of two different owners
def HoleOwners(
    Model: NativeModel,
) -> tuple[NativeOperation, NativeFeature, NativeFeature]:
    (Operation,) = (
        ItemValue for ItemValue in Model.operations if ItemValue.kind == "hole"
    )
    (Parent,) = (
        ItemValue
        for ItemValue in Model.features
        if ItemValue.object_id == Operation.object_id
    )
    (Child,) = (
        ItemValue
        for ItemValue in Model.features
        if ItemValue.object_id == Operation.profile_id
    )
    if (
        Parent.class_name != "moSketchHole"
        or Child.kind != "Sketch"
        or Parent.native_end != Child.native_offset
    ):
        raise ValueError("unsupported hole and sketch ownership")
    return Operation, Parent, Child


# rounded keyword text is an independent guard after typed parameter ownership is proven
def SealLength(
    Dimension: NativeDimension, Scalar: NativeScalar, Display: LinearDisplay
) -> NativeDimension:
    if Scalar.value <= 0 or Scalar.object_id is None:
        raise ValueError("nonpositive or anonymous hole parameter")
    if Display.UnitName == "in":
        Bound = BindInch(Dimension, {Scalar.name: (Scalar,)}, Display.Decimals)
        if Bound.value_mm is None:
            raise ValueError("inch hole display disagrees with its typed scalar")
        return Bound
    Shown = InchDecimal(Dimension.source_text)
    Value = Scalar.value * 1000
    if (
        Display.UnitName != "mm"
        or Display.Decimals is None
        or Shown is None
        or Shown[1] > Display.Decimals
        or not (
            abs(Shown[0] - Value) <= 0.5 * 10**-Display.Decimals
            or IsClose(Shown[0], Value, rel_tol=0, abs_tol=1e-12)
        )
    ):
        raise ValueError("millimetre hole display disagrees with its typed scalar")
    return Replace(
        Dimension,
        value_mm=Value,
        native_value=Scalar.value,
        native_offset=Scalar.value_offset,
        native_role=Scalar.role,
        operands=Scalar.operands,
    )


# a profile declaration can use the hole dimension name only after the radial class owns it
def BindProfile(
    Model: NativeModel, Resolved: bytes, Child: NativeFeature, MapValue: MapSnapshot
) -> NativeDimension:
    (Target,) = (
        DimensionValue
        for DimensionValue in Child.dimensions
        if DimensionValue.kind == "diameter"
    )
    if (
        sum(DimensionValue.name == Target.name for DimensionValue in Child.dimensions)
        != 1
    ):
        raise ValueError("ambiguous profile dimension declaration")
    (Start,) = (
        ClassValue.offset
        for ClassValue in Model.classes
        if ClassValue.name == "sgCircleDim"
        and (Child.native_offset or 0) < ClassValue.offset < (Child.native_end or 0)
    )
    (Scalar,) = (
        ItemValue
        for ItemValue in Model.scalars
        if ItemValue.name_offset == Start + 6 + len("sgCircleDim") + 6
        and ItemValue.name == Target.name
        and ItemValue.value_offset < (Child.native_end or 0)
    )
    CircleScalar(Resolved, Start, MapValue, Scalar)
    assert Model.linear_display is not None
    return SealLength(Target, Scalar, Model.linear_display)


# the hole depth is a separate typed distance even when the displayed names collide
def BindDepth(
    Model: NativeModel,
    Resolved: bytes,
    Parent: NativeFeature,
    Child: NativeFeature,
    Profile: NativeDimension,
    MapValue: MapSnapshot,
) -> NativeDimension | None:
    if not Parent.dimensions:
        return None
    (Target,) = Parent.dimensions
    if Target.kind != "depth" or Profile.native_offset is None:
        raise ValueError("unsupported simple hole depth declaration")
    (Scalar,) = (
        ItemValue
        for ItemValue in Model.scalars
        if ItemValue.name == Target.name
        and Profile.native_offset < ItemValue.name_offset
        and ItemValue.value_offset < (Child.native_end or 0)
    )
    DepthScalar(Resolved, Child.native_end or 0, MapValue, Scalar)
    assert Model.linear_display is not None
    return SealLength(Target, Scalar, Model.linear_display)


# confirmed fields replace only the matched owner and preserve remaining native evidence
def ApplyDims(
    Model: NativeModel,
    Operation: NativeOperation,
    Parent: NativeFeature,
    Child: NativeFeature,
    Profile: NativeDimension,
    Depth: NativeDimension | None,
) -> NativeModel:
    ProfileDims = tuple(
        Profile if DimensionValue.name == Profile.name else DimensionValue
        for DimensionValue in Child.dimensions
    )
    Features = tuple(
        (
            Replace(Feature, dimensions=ProfileDims)
            if Feature is Child
            else (
                Replace(Feature, dimensions=(Depth,))
                if Feature is Parent and Depth is not None
                else Feature
            )
        )
        for Feature in Model.features
    )
    Sketches = tuple(
        (
            Replace(Sketch, dimensions=ProfileDims)
            if Sketch.object_id == Child.object_id
            else Sketch
        )
        for Sketch in Model.sketches
    )
    Operations = tuple(
        (
            Replace(ItemValue, length_mm=Depth.value_mm)
            if ItemValue is Operation and Depth is not None
            else ItemValue
        )
        for ItemValue in Model.operations
    )
    return Replace(Model, features=Features, sketches=Sketches, operations=Operations)


# only saved simple holes with independently typed local bindings may refine generic recovery
def BindHole(
    Model: NativeModel, Archive: SldprtArchive, Resolved: bytes, StreamName: str
) -> NativeModel:
    if (
        StreamName != KResolvedFeaturesStream
        or Model.linear_display is None
        or Model.linear_display.UnitName not in {"mm", "in"}
        or not any(ItemValue.kind == "hole" for ItemValue in Model.operations)
    ):
        return Model
    try:
        Operation, Parent, Child = HoleOwners(Model)
        if Parent.native_offset is None:
            return Model
        MapValue = HoleMap(Archive, Parent.native_offset)
        Profile = BindProfile(Model, Resolved, Child, MapValue)
        Depth = BindDepth(Model, Resolved, Parent, Child, Profile, MapValue)
        return ApplyDims(Model, Operation, Parent, Child, Profile, Depth)
    except (ArchiveError, KeyError, TypeError, ValueError):
        return Model
