# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import pi

from CaptureTools.Catalogue.Recipes.ExpectedRecipe import ExpectedRecipe
from CaptureTools.Catalogue.SolidWorks.CheckSweepSources import CheckSweepSources
from CaptureTools.Catalogue.SolidWorks.CheckCombine import Near, Vector


def CheckThinSweep(case, observed):
    expected=ExpectedRecipe(case); body=observed["result_body"]
    if (observed["body_count"]!=1 or observed["surface_body_count"]!=0 or not Vector(body["bounds_mm"],sum(expected["bounds_mm"],[]))
            or not Vector(body["center_of_mass_mm"],expected["center_of_mass_mm"]) or not Near(body["volume_mm3"],expected["volume_mm3"])):
        raise ValueError("thin sweep solid differs")
    faces=observed["sweep_faces"]; cylinders=[face for face in faces if face["kind"]=="cylinder"]
    if len(faces)!=4 or len(cylinders)!=2 or any(face["owner_equality"]!=1 for face in faces): raise ValueError("thin sweep face roster differs")
    for radius in (3,4):
        matches=[face for face in cylinders if Near(face["radius_mm"],radius) and Near(face["area_mm2"],60*pi*radius)
                 and (Vector(face["axis"],[1,0,0]) or Vector(face["axis"],[-1,0,0])) and Vector(face["axis_point_mm"][1:],[0,0])]
        if len(matches)!=1: raise ValueError("thin sweep wall geometry differs")
    for x,normal in ((0,[-1,0,0]),(30,[1,0,0])):
        matches=[face for face in faces if face["kind"]=="plane" and Vector(face["normal"],normal) and Near(face["area_mm2"],7*pi)
                 and len(face["plane_params_m"])==6 and Near(face["plane_params_m"][3]*1000,x)]
        if len(matches)!=1: raise ValueError("thin sweep end face differs")
    features=observed["feature_tree"]; names=[item["name"] for item in features]
    if (len(names)!=len(set(names)) or not {"SweepProfile","SweepPath","ThinSweepFeature"}<=set(names)
            or any(item["suppressed"] is not False or item["warning"] is not False or item["error_code"]!=0 for item in features)):
        raise ValueError("thin sweep feature tree differs")
    owner=next(item for item in features if item["name"]=="ThinSweepFeature")
    if owner["type"]!="Sweep" or not {"SweepProfile","SweepPath"}<=set(owner["parents"]):
        raise ValueError("thin sweep profile or path parent differs")
    profiles=observed["sweep_profiles"]
    if profiles["profile_fully_defined"] is not True or profiles["path_fully_defined"] is not True:
        raise ValueError("thin sweep profiles not fully defined")
    circles=profiles["profile"]; lines=profiles["path"]
    if (len(circles)!=1 or circles[0]["kind"]!="circle" or circles[0]["construction"] is not False
            or not Vector(circles[0]["center_mm"],[0,0,0]) or not Near(circles[0]["radius_mm"],3)
            or len(lines)!=1 or lines[0]["kind"]!="line" or lines[0]["construction"] is not False
            or not ((Vector(lines[0]["start_mm"],[0,0,0]) and Vector(lines[0]["end_mm"],[30,0,0])) or
                    (Vector(lines[0]["end_mm"],[0,0,0]) and Vector(lines[0]["start_mm"],[30,0,0])))):
        raise ValueError("thin sweep profile or path geometry differs")
    native=observed["sweep"]
    CheckSweepSources(native)
    if (native["circular_profile"] is not False or native["thin"] is not True or native["thin_type"]!=0 or not Near(native["thickness_m"],.001)
            or native["twist_type"]!=0 or not Near(native["twist_angle"],0)
            or 1 not in native["profile_equalities"] or len(native["path_equalities"])!=1 or 1 not in native["path_equalities"][0]):
        raise ValueError("thin sweep native profile, path or mode differs")
    if observed["units_code"]!=5: raise ValueError("thin sweep display units differ")
