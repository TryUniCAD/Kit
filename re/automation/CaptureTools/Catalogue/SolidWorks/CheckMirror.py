# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from itertools import product
from math import isclose, isfinite


# native scalar and point comparisons reject missing axes nonfinite values and boolean substitutions
def MirrorNear(Actual, Expected):
    return type(Actual) in (int,float) and isfinite(Actual) and isclose(Actual,Expected,rel_tol=1e-9,abs_tol=1e-6)


# every box vertex has one exact semantic counterpart so duplicate or substituted bodies cannot satisfy the roster
def MirrorPoints(Actual, Expected):
    return isinstance(Actual,list) and len(Actual)==len(Expected) and all(
        isinstance(Point,list) and len(Point)==3 for Point in Actual) and all(
        sum(all(MirrorNear(A,B) for A,B in zip(Point,Corner,strict=True)) for Point in Actual)==1 for Corner in Expected)


# typed operation identity and actual source references complement the independently predicted mirrored body geometry
def CheckMirror(Program, Feature, Observed):
    Reading=Feature["operation"];Seed=Program["seed"];Width=Seed["width_mm"];Depth=Seed["depth_mm"];Height=Seed["height_mm"]
    if Feature["type"]!="MirrorSolid" or not {"SeedFeature","Right Plane"} <= set(Feature["parents"]) or not isinstance(Reading,dict) or Reading["kind"]!="mirror_body":
        raise ValueError("SOLIDWORKS mirror lacks its typed seed and original plane dependencies")
    Merged=Program["operation"]["merge_result"]==1
    if Reading["merge"] is not Merged or Reading["knit"] is not False or type(Reading["pattern_body_count"]) is not int or Reading["pattern_body_count"]!=1 or Reading["pattern_body_names"]!=["SeedBody"]:
        raise ValueError("SOLIDWORKS mirror body scope or unsupported merge options differ")
    if Reading["plane_owner_name"]!="Right Plane" or Reading["plane_owner_type"]!="RefPlane" or Reading["plane_is_reference"] is not True or type(Reading["plane_parent_equality"]) is not int or Reading["plane_parent_equality"]!=1:
        raise ValueError("SOLIDWORKS mirror lost its original YZ datum identity")
    Source=Reading["source_body"];Corners=list(product((0.0,Width),(0.0,Depth),(0.0,Height)))
    if type(Source["body_count"]) is not int or Source["body_count"]!=1 or type(Source["surface_body_count"]) is not int or Source["surface_body_count"]!=0 or Source["body_name"]!="SeedBody" or (len(Source["bounds_mm"])!=6 or any(not MirrorNear(A,B) for A,B in zip(Source["bounds_mm"],[0,0,0,Width,Depth,Height],strict=True))) or not MirrorPoints(Source["vertices_mm"],Corners):
        raise ValueError("SOLIDWORKS mirror rollback source body differs")
    for Key in ("face_count","seed_face_count"):
        if type(Source[Key]) is not int or Source[Key]!=6:raise ValueError("SOLIDWORKS mirror seed face roster differs")
    if (len(Source["face_planar"])!=6 or any(Value is not True for Value in Source["face_planar"])) or Source["face_owner_names"]!=["SeedFeature"]*6:
        raise ValueError("SOLIDWORKS mirror source faces lost their seed ownership")
    for Key,Count in (("face_owner_equalities",6),("seed_face_body_equalities",6),("face_seed_matches",6),("selected_body_equalities",1)):
        if len(Source[Key])!=Count or any(type(Value) is not int or Value!=1 for Value in Source[Key]):raise ValueError("SOLIDWORKS mirror source reference identity differs")
    Matrix=Reading["transform_array"]
    if len(Matrix)!=16 or any(type(Value) not in (int,float) or not isfinite(Value) for Value in Matrix):raise ValueError("SOLIDWORKS mirror transform is incomplete")
    if not isclose(abs(Matrix[12]),1.0,rel_tol=1e-9,abs_tol=1e-9):raise ValueError("SOLIDWORKS mirror transform has an unsupported scale")
    for I in range(3):
        for J in range(3):
            if not isclose(sum(Matrix[I*3+K]*Matrix[J*3+K] for K in range(3)),1.0 if I==J else 0.0,rel_tol=1e-9,abs_tol=1e-9):raise ValueError("SOLIDWORKS mirror transform axes are not orthonormal")
    # a merged result reports an identity transform so its measured body carries the proof of the reflection
    Sign=1 if Merged else -1
    for Point in Corners:
        Actual=[Matrix[12]*sum(Point[J]*Matrix[J*3+I] for J in range(3))+Matrix[9+I]*1000 for I in range(3)]
        if any(not MirrorNear(A,B) for A,B in zip(Actual,(Sign*Point[0],Point[1],Point[2]),strict=True)):raise ValueError("SOLIDWORKS mirror transform differs from its merge choice")
    Bodies=Observed["mirror_bodies"]
    Spans={"SeedBody":(-Width,Width)} if Merged else {"SeedBody":(0.0,Width),"MirrorBody":(-Width,0.0)}
    if len(Bodies)!=len(Spans) or {Body["name"] for Body in Bodies}!=set(Spans):raise ValueError("SOLIDWORKS mirror result body identities differ")
    for Body in Bodies:
        Raw=Body["mass_properties_si"]
        if not isinstance(Raw,list) or len(Raw)!=12 or any(type(Value) not in (int,float) or not isfinite(Value) for Value in Raw) or not MirrorNear(Body["density_kg_m3"],1.0) or any(Raw[Index]<=0 for Index in (3,4,5)):
            raise ValueError("SOLIDWORKS mirror lacks complete independently measured body mass properties")
        if not MirrorNear(Raw[3]*1e9,Body["volume_mm3"]) or not MirrorNear(Raw[4]*1e6,Body["surface_area_mm2"]) or not isclose(Raw[5],Raw[3],rel_tol=1e-9,abs_tol=1e-15) or len(Body["center_of_mass_mm"])!=3 or any(not MirrorNear(A*1000,B) for A,B in zip(Raw[:3],Body["center_of_mass_mm"],strict=True)):
            raise ValueError("SOLIDWORKS mirror body mass witness differs from retained SI values")
        Left,Right=Spans[Body["name"]];Length=Right-Left
        Seam=(0.0,) if Merged and Body["face_count"]==10 else ()
        ExpectedBounds=[Left,0,0,Right,Depth,Height]
        if Body["face_count"]!=(10 if Seam else 6) or (len(Body["face_planar"])!=Body["face_count"] or any(Value is not True for Value in Body["face_planar"])) or not MirrorPoints(Body["vertices_mm"],list(product((Left,Right)+Seam,(0.0,Depth),(0.0,Height)))):
            raise ValueError("SOLIDWORKS mirror result topology differs")
        if not MirrorNear(Body["surface_area_mm2"],2*(Length*Depth+Length*Height+Depth*Height)) or not MirrorNear(Body["volume_mm3"],Length*Depth*Height) or len(Body["center_of_mass_mm"])!=3 or any(not MirrorNear(A,B) for A,B in zip(Body["center_of_mass_mm"],[(Left+Right)/2,Depth/2,Height/2],strict=True)) or len(Body["bounds_mm"])!=6 or any(not MirrorNear(A,B) for A,B in zip(Body["bounds_mm"],ExpectedBounds,strict=True)):
            raise ValueError("SOLIDWORKS mirror result body measurements differ")
