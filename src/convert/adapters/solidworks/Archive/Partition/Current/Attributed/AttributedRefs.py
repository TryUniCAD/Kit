# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Mapping
from math import isfinite as IsFinite
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Partition.Current.Attributed.AttributedShapes import (
    KAttributedShapes,
    KAttributedTargets,
)
from convert.adapters.solidworks.Archive.Partition.XmtNode import XmtNode


# every field used for reachability must resolve to its admitted native target domain
def AttributedRefs(Nodes: Mapping[int, XmtNode], NodeValue: XmtNode) -> tuple[int, ...]:
    References: list[int] = []
    for Field in KAttributedShapes[NodeValue.KindValue].FieldsValue:
        if Field.EncodingValue == "p":
            Targets = (
                NodeValue.Indexes(Field.NameValue)
                if Field.CountValue
                else (NodeValue.Integer(Field.NameValue),)
            )
            Admitted = KAttributedTargets.get(
                Field.PointerClass, frozenset((Field.PointerClass,))
            )
            for IndexValue in Targets:
                if not IndexValue:
                    continue
                if (
                    IndexValue not in Nodes
                    or Nodes[IndexValue].KindValue not in Admitted
                ):
                    raise ValueError("unqualified attributed active pointer target")
                References.append(IndexValue)
        elif Field.EncodingValue in ("f", "v"):
            Value = NodeValue.FieldsValue[Field.NameValue]
            Members = (
                CastValue(tuple[object, ...], Value)
                if isinstance(Value, tuple)
                else (Value,)
            )
            if any(
                type(Member) is not float or not IsFinite(Member) for Member in Members
            ):
                raise ValueError("attributed active record has nonfinite geometry")
    return tuple(References)
