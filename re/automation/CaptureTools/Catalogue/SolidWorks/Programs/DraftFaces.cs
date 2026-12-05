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
    static int[] DraftFaceIndices(double[][][] Candidates)
    {
        if(Candidates==null) throw new InvalidOperationException("Draft selector requires exactly six authored seed faces");
        Check(Candidates.Length==6,"Draft selector requires exactly six authored seed faces");
        var Matches=new List<int>();
        var Axes=new[]{2,0,0,1,1,2}; var Locations=new[]{0.0,0.0,.04,0.0,.02,.01};
        for(int Face=0;Face<6;Face++) {
            int Axis=Axes[Face]; double Location=Locations[Face];
            var Corners=(from X in new[]{0.0,.04} from Y in new[]{0.0,.02} from Z in new[]{0.0,.01}
                let Point=new[]{X,Y,Z} where Point[Axis].Equals(Location) select Point).ToArray();
            var Found=new List<int>();
            for(int Index=0;Index<Candidates.Length;Index++) {
                var Points=Candidates[Index];
                if(Points==null || Points.Length<4 || Points.Any(Point=>Point==null || Point.Length!=3)) continue;
                Func<double[],double[],bool> Same=(A,B)=>A.Zip(B,(X,Y)=>Math.Abs(X-Y)).All(Delta=>Delta<=HoleFaceToleranceMetres);
                if(Points.All(Point=>Corners.Any(Corner=>Same(Point,Corner))) && Corners.All(Corner=>Points.Any(Point=>Same(Point,Corner)))) Found.Add(Index);
            }
            Check(Found.Count==1,"Draft selector requires exactly one match for every seed plane");
            Matches.Add(Found[0]);
        }
        Check(Matches.Distinct().Count()==6,"Draft selector requires six distinct seed planes");
        return Matches.Take(5).ToArray();
    }

    static double[][] DraftFacePoints(IFace2 Face)
    {
        var Surface=NativeAs<ISurface>(Face.GetSurface());
        if(Surface==null || !Surface.IsPlane()) return null;
        var Ends=Array(Face.GetEdges()).Cast<IEdge>().Select(FilletEndpoints).ToArray();
        return Ends.Any(Points=>Points==null)?null:Ends.SelectMany(Points=>Points).ToArray();
    }

    object DraftFaceWitness(IFace2 Face,IFeature Seed)
    {
        var Body=NativeAs<IBody2>(Face.GetBody());var Owner=NativeAs<IFeature>(Face.GetFeature());
        var Points=DraftFacePoints(Face);var Normal=Face.Normal as double[];
        if(Points==null) throw new InvalidOperationException("Draft requires an actual planar owned source face");
        Check(Body!=null && Owner!=null && Normal!=null && Normal.Length==3,"Draft requires an actual planar owned source face");
        return Row("body_name",Body.Name,"owner_name",Owner.Name,"owner_equality",app.IsSame(Owner,Seed),
            "normal",Normal,"points_mm",Points.Select(Point=>Point.Select(Value=>Value*1000).ToArray()).ToArray());
    }

    IFace2[] DraftSourceFaces(IModelDoc2 Document)
    {
        var Bodies=Array((NativeCast<IPartDoc>(Document)).GetBodies2(0,false)).Cast<IBody2>().ToArray();
        Check(Bodies.Length==1 && Bodies[0].Name=="SeedBody","Draft requires exactly one named seed body");
        var Faces=Array(Bodies[0].GetFaces()).Cast<IFace2>().ToArray();
        return DraftFaceIndices(Faces.Select(DraftFacePoints).ToArray()).Select(Index=>Faces[Index]).ToArray();
    }
}
