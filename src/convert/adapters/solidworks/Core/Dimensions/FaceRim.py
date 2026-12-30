# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from math import dist as Distance, isclose as IsClose, ulp as UnitStep
from re import fullmatch as FullMatch

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar


# a face sketch can store its closed rim after two support proxies outside the profile list
def IsFaceRim(Markers: tuple[NativeMarker, ...], Marker: NativeMarker) -> bool:
    if (
        len(Markers) != 5
        or Markers[-1] is not Marker
        or Marker.native_kind != 1
        or Marker.locus != "04000200"
        or Marker.object_index != 1
        or Marker.endpoint_indices != (1, 1)
        or Marker.data[84:86] != bytes(2)
        or Marker.data[86:102] != b"\xfe\xff\xff\xff" * 4
    ):
        return False
    Center, Perimeter, Proxy, Support, _ = Markers
    return (
        Center.semantic == "point"
        and Center.profile_role == Perimeter.profile_role == 1
        and Center.coordinates_mm is not None
        and Perimeter.coordinates_mm is not None
        and Perimeter.locus == Proxy.locus == "05000100"
        and Perimeter.object_index == 1
        and Proxy.object_index is None
        and Support.semantic == "reference"
        and Support.endpoint_indices is None
    )


# the construction role is independent of the face attachment layout
def IsActiveRim(Markers: tuple[NativeMarker, ...], Marker: NativeMarker) -> bool:
    return Marker.profile_role == 1 and IsFaceRim(Markers, Marker)


# only the driving diameter owned by this rim can recover a rounded metric display
def BindRim(
    Dimension: NativeDimension,
    Named: tuple[NativeScalar, ...],
    Markers: tuple[NativeMarker, ...],
    Precision: int | None,
    Stream: str,
) -> NativeDimension:
    if (
        len(Named) != 1
        or Dimension.native_offset is not None
        or Dimension.kind != "diameter"
        or Precision is None
        or not 0 <= Precision <= 12
        or not Markers
        or not IsActiveRim(Markers, Markers[-1])
    ):
        return Dimension
    (Scalar,) = Named
    Center = Markers[0].coordinates_metres
    Point = Markers[1].coordinates_metres
    Label = FullMatch(
        r"<MOD-DIAM>([0-9]{1,12}(?:[.][0-9]{1,12})?)", Dimension.source_text.strip()
    )
    if (
        Label is None
        or Center is None
        or Point is None
        or Scalar.role != "driving"
        or Scalar.object_id is None
        or Scalar.name != Dimension.name
        or len(Scalar.operands) != 1
        or Scalar.operands[0].kind_code != 0x8136
        or Scalar.operands[0].entity_index != 0
        or not Markers[-1].offset < Scalar.name_offset < Scalar.value_offset
        or Scalar.operands[0].offset + 2 > Markers[-1].offset + Markers[-1].length
        or not 0 < Scalar.value < 1e9
        or not IsClose(
            2 * Distance(Center, Point), Scalar.value, rel_tol=1e-10, abs_tol=1e-13
        )
    ):
        return Dimension
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        Measured = Decimal(str(Scalar.value)) * 1000
        DisplayStep = Decimal(1).scaleb(-Precision)
        Display = Decimal(Label[1])
        Noise = Decimal(str(4 * UnitStep(Scalar.value))) * 1000
        if Measured.quantize(DisplayStep) != Display and not (
            Display == Display.quantize(DisplayStep)
            and Noise < DisplayStep / 1000
            and abs(Measured - (Display - DisplayStep / 2)) <= Noise
        ):
            return Dimension
    return Replace(
        Dimension,
        value_mm=float(Measured),
        native_value=Scalar.value,
        native_role=Scalar.role,
        native_offset=Scalar.value_offset,
        native_stream=Stream,
        operands=Scalar.operands,
    )
