# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# reflection preserves each independently known seed volume and reverses only its X coordinates
def ExpectedMirror(Program):
    Seed = Program["seed"]
    Width, Depth, Height = (Seed[Name] for Name in ("width_mm", "depth_mm", "height_mm"))
    return {"body_count":1 if Program["operation"]["merge_result"] else 2,"volume_mm3":2*Width*Depth*Height,
        "center_of_mass_mm":[0.0,Depth/2,Height/2],"bounds_mm":[[-Width,0.0,0.0],[Width,Depth,Height]]}
