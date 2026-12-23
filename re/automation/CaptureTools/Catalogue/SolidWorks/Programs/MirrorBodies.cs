// SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
// SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
//
// This SPDX license identifier and copyright notice must not be
// removed, altered, or obscured. Doing so is a material breach of
// the PolyForm Strict License 1.0.0 and voids all licenses granted
// to you under it immediately and permanently.

using System;
using System.Linq;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    static double[] MirrorBounds(IBody2 Body)
    {
        var Bounds=new double[6];
        for(int Index=0;Index<6;Index++) {
            var Direction=new double[3];Direction[Index%3]=Index<3?-1:1;double First=0,Second=0,Third=0;
            Check(Body.GetExtremePoint(Direction[0],Direction[1],Direction[2],out First,out Second,out Third),"Measure mirror body extreme");Bounds[Index]=new[]{First,Second,Third}[Index%3]*1000;
        }
        return Bounds;
    }

    static double[] MirrorMass(IBody2 Body)
    {
        var Mass=Body.GetMassProperties(1.0) as double[];
        Check(Mass!=null && Mass.Length==12 && Mass.All(Value=>!double.IsNaN(Value) && !double.IsInfinity(Value)) && Mass[3]>0 && Mass[4]>0 && Mass[5]>0,"Measure each mirror solid body independently at explicit density");
        return Mass;
    }

    static object MirrorBodyWitness(IBody2 Body,double[] Mass)
    {
        return Row("name",Body.Name,"mass_properties_si",Mass,"density_kg_m3",1.0,"volume_mm3",Mass[3]*1e9,"surface_area_mm2",Mass[4]*1e6,"center_of_mass_mm",Mass.Take(3).Select(Value=>Value*1000).ToArray(),"bounds_mm",MirrorBounds(Body),
            "face_count",Body.GetFaceCount(),"face_planar",Array(Body.GetFaces()).Cast<IFace2>().Select(Face=>(NativeCast<ISurface>(Face.GetSurface())).IsPlane()).ToArray(),
            "vertices_mm",Array(Body.GetVertices()).Cast<IVertex>().Select(Vertex=>Array(Vertex.GetPoint()).Select(Value=>Convert.ToDouble(Value)*1000).ToArray()).ToArray());
    }
}
