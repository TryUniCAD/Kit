# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


def DrivingControl(Owner, Name, Field, Default, Domain, Unit, Edit, Planned=True):
    # An unplanned control keeps its frozen structure capture: an option code has no range to learn from,
    # and the chamfer study reads the structure capture of its baseline recipe.
    return {"defaults": {Name: Default}, "units": {Name: Unit}, "native_fields": {Name: (Owner, Field)},
            "domains": {Name: Domain} if Planned else {}, "edit_domains": {} if Planned else {Name: Domain},
            "written_edit": (Name, Edit)}


def AddControl(Descriptor, Control):
    for Key, Value in Control.items():
        if isinstance(Value, dict):
            Descriptor[Key] = {**Descriptor.get(Key, {}), **Value}


def ControlBindings(Descriptor):
    return {Name: {"owner": Owner, "field": Field} for Name, (Owner, Field) in Descriptor["native_fields"].items()}


def ControlDomain(Descriptor, Name):
    return {**Descriptor["domains"], **Descriptor.get("edit_domains", {})}[Name]
