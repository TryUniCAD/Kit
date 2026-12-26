# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from CaptureTools.Catalogue.Recipes.ExpectedRecipe import ExpectedRecipe
from CaptureTools.Catalogue.SolidWorks.CheckCombine import Near, Vector
from CaptureTools.Catalogue.SolidWorks.CheckControls import CheckControls


def CheckPlanarSurface(case, observed):
    expected=ExpectedRecipe(case); alternate=case["parameters"]["boundary_choice"]==1; body=observed["surface"]
    if (observed["body_count"]!=0 or observed["surface_body_count"]!=1 or body["face_count"]!=1 or body["edge_count"]!=4
            or not Vector(body["bounds_mm"],sum(expected["bounds_mm"],[])) or not Near(body["area_mm2"],expected["surface_area_mm2"])
            or body["face_owner_equality"]!=1):
        raise ValueError("planar surface topology or area differs")
    normal=body["normal"]; plane=body["plane_params_m"]
    if (not (Vector(normal,[0,0,1]) or Vector(normal,[0,0,-1])) or not isinstance(plane,list) or len(plane)!=6
            or not (Vector(plane[:3],[0,0,1]) or Vector(plane[:3],[0,0,-1])) or not Near(plane[5],0)):
        raise ValueError("planar surface is not on XY")
    features=observed["feature_tree"]; names=[item["name"] for item in features]
    if (len(names)!=len(set(names)) or not {"SurfaceProfile","AlternateProfile","PlanarSurfaceFeature"}<=set(names)
            or any(item["suppressed"] is not False or item["warning"] is not False or item["error_code"]!=0 for item in features)):
        raise ValueError("planar surface feature tree differs")
    owner=next(item for item in features if item["name"]=="PlanarSurfaceFeature")
    if owner["type"]!="PlanarSurface" or ("AlternateProfile" if alternate else "SurfaceProfile") not in owner["parents"]:
        raise ValueError("planar surface profile parent differs")
    edges=[edge["endpoints_mm"] for edge in body["edges"] if edge["coedge_count"]==1]
    for name, width, height, bounding in (("profile",case["parameters"]["width_mm"],20,not alternate),("alternate_profile",30,12,alternate)):
        profile=body[name]; lines=profile["entities"]
        if (profile["fully_defined"] is not True or not Near(profile["width_mm"],width) or profile["width_driven_state"]!=2 or len(lines)!=4
                or any(line["kind"]!="line" or line["construction"] is not False for line in lines)):
            raise ValueError("planar surface width driver or profile differs")
        for first,last in (([0,0,0],[width,0,0]),([width,0,0],[width,height,0]),([width,height,0],[0,height,0]),([0,height,0],[0,0,0])):
            def matches(ends):
                return sum(len(pair)==2 and any(Vector(a,first) and Vector(b,last) for a,b in (pair,pair[::-1])) for pair in ends)
            if matches([[line["start_mm"],line["end_mm"]] for line in lines])!=1 or bounding and matches(edges)!=1:
                raise ValueError("planar surface boundary differs")
    boundaries=observed["planar_boundaries"]
    chosen,other=("alternate_equality","profile_equality") if alternate else ("profile_equality","alternate_equality")
    if (len(boundaries)!=1 or boundaries[0][other]==1 or not (boundaries[0][chosen]==1 or not alternate and boundaries[0]["sketch_equality"]==1)):
        raise ValueError("planar surface native profile selection differs")
    CheckControls(case, observed)
