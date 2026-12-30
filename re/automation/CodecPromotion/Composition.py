# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from re import fullmatch


# require an active dependency on a feature verified by the independent controls
def CheckComposed(Checks, Controls):
    Prefix = "/document/feature_timeline/$tuple/"
    if not any(
        Pointer.startswith(("/document/sketches/", "/document/feature_timeline/"))
        and ("/definition/" in Pointer or "/geometry/" in Pointer)
        and any(Control["expect"].get(Pointer) == Value for Control in Controls)
        for Pointer, Value in Checks.items()
    ):
        raise ValueError(
            "composition needs a shared feature definition or geometry measurement"
        )
    Kinds = {
        Pointer[: -len("kind/value")]: Value
        for Pointer, Value in Checks.items()
        if fullmatch(
            r"/document/feature_timeline/\$tuple/(0|[1-9][0-9]*)/kind/value", Pointer
        )
        and isinstance(Value, str)
        and Value
    }
    for First, Prior in Kinds.items():
        Owner = Checks.get(First + "id")
        if (
            not isinstance(Owner, str)
            or not Owner
            or Checks.get(First + "suppressed") is not False
        ):
            continue
        if not all(
            any(
                fullmatch(
                    r"/document/feature_timeline/\$tuple/(0|[1-9][0-9]*)/kind/value",
                    PathName,
                )
                and Value == Prior
                and Control["expect"].get(PathName[:-10] + "suppressed") is False
                for PathName, Value in Control["expect"].items()
            )
            for Control in Controls
        ):
            continue
        for Later, Other in Kinds.items():
            Target = Checks.get(Later + "id")
            if (
                int(Later[len(Prefix) : -1]) > int(First[len(Prefix) : -1])
                and Prior != Other
                and isinstance(Target, str)
                and Target
                and Target != Owner
                and Checks.get(Later + "suppressed") is False
                and any(
                    PathName.startswith(Later + "input_feature_ids/$tuple/")
                    and fullmatch("0|[1-9][0-9]*", PathName.split("/")[-1])
                    and Value == Owner
                    for PathName, Value in Checks.items()
                )
            ):
                return
    raise ValueError(
        "composed case requires linked active features and a prerequisite verified in the holdouts"
    )
