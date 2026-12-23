// SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
// SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
//
// This SPDX license identifier and copyright notice must not be
// removed, altered, or obscured. Doing so is a material breach of
// the PolyForm Strict License 1.0.0 and voids all licenses granted
// to you under it immediately and permanently.

using System;
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    Dictionary<string,object> ScaleSource(IModelDoc2 Document,IBody2[] Selected)
    {
        var Bodies=Array((NativeCast<IPartDoc>(Document)).GetBodies2(0,false)).Cast<IBody2>().ToArray();
        var Body=Bodies[ScaleBodyIndex(Bodies.Select(Found=>Found.Name).ToArray())];
        var Seed=Features(Document).Single(Found=>Found.Name=="SeedFeature");
        Check(Seed.GetTypeName2()=="Extrusion","Scale rollback requires the authored seed extrusion");
        var SeedFaces=Array(Seed.GetFaces()).Cast<IFace2>().ToArray();
        var Faces=Array(Body.GetFaces()).Cast<IFace2>().ToArray();
        var Bounds=new double[6];
        for(int Index=0;Index<6;Index++) {
            var Direction=new double[3]; Direction[Index%3]=Index<3?-1:1;
            double First=0,Second=0,Third=0;
            Check(Body.GetExtremePoint(Direction[0],Direction[1],Direction[2],out First,out Second,out Third),"Measure pre-scale source extreme");
            Bounds[Index]=new[]{First,Second,Third}[Index%3]*1000;
        }
        return Row("body_count",Bodies.Length,"body_name",Body.Name,
            "surface_body_count",Array((NativeCast<IPartDoc>(Document)).GetBodies2(1,false)).Length,
            "bounds_mm",Bounds,"vertices_mm",Array(Body.GetVertices()).Cast<IVertex>()
                .Select(Vertex=>Array(Vertex.GetPoint()).Select(Value=>Convert.ToDouble(Value)*1000).ToArray()).ToArray(),
            "face_count",Body.GetFaceCount(),"seed_face_count",SeedFaces.Length,
            "face_planar",Faces.Select(Face=>(NativeCast<ISurface>(Face.GetSurface())).IsPlane()).ToArray(),
            "face_owner_names",Faces.Select(Face=>(NativeCast<IFeature>(Face.GetFeature())).Name).ToArray(),
            "face_owner_equalities",Faces.Select(Face=>app.IsSame(Face.GetFeature(),Seed)).ToArray(),
            "seed_face_body_equalities",SeedFaces.Select(Face=>app.IsSame(Face.GetBody(),Body)).ToArray(),
            "face_seed_matches",Faces.Select(Face=>SeedFaces.Count(SeedFace=>Face.IsSame(SeedFace))).ToArray(),
            "selected_body_equalities",Selected.Select(Found=>app.IsSame(Found,Body)).ToArray());
    }
}
