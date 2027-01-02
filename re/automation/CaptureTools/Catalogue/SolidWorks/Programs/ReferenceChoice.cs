// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

public sealed partial class SolidWorksCapture
{
    // the axis and millimetre position of the plane that each choice defines
    static readonly Dictionary<string,double[][]> ReferencePlanePositions=new Dictionary<string,double[][]> {
        {"plane-coincident",new[]{new[]{2.0,10},new[]{2.0,0}}},
        {"plane-mid",new[]{new[]{2.0,5},new[]{1.0,10}}},
        {"plane-parallel",new[]{new[]{2.0,10},new[]{2.0,0}}},
        {"plane-perpendicular",new[]{new[]{0.0,20},new[]{0.0,0}}},
        {"plane-tangent",new[]{new[]{0.0,10},new[]{0.0,-10}}},
        {"plane-projected",new[]{new[]{0.0,10},new[]{1.0,10}}}
    };

    static double ReferenceChoice(IFeature Plane,string Recipe)
    {
        var Frame=ReferenceTransform(NativeCast<IRefPlane>(Plane.GetSpecificFeature2()).Transform);
        var Normal=(double[])Frame["normal"]; var Origin=(double[])Frame["origin_mm"];
        return System.Array.FindIndex(ReferencePlanePositions[Recipe],Position=>
            Math.Abs(Math.Abs(Normal[(int)Position[0]])-1)<1e-8 && Math.Abs(Origin[(int)Position[0]]-Position[1])<1e-6);
    }

    static ISketchPoint ProjectionSource(IModelDoc2 Document,bool Second)
    {
        var Sketch=NativeCast<ISketch>(Features(Document).Single(Feature=>Feature.Name=="ProjectionPoint").GetSpecificFeature2());
        return Array(Sketch.GetSketchPoints2()).Cast<ISketchPoint>().Single(Point=>(Math.Abs(Point.X)<1e-8)==Second);
    }

    static object[] ReferenceChoiceEntities(IModelDoc2 Document,string Recipe,bool Second)
    {
        switch(Recipe) {
            case "plane-coincident": return new object[]{ReferenceFace(Document,new[]{0.0,0,Second?-1:1})};
            case "plane-mid": return Second
                ?new object[]{ReferenceFace(Document,new[]{0.0,-1,0}),ReferenceFace(Document,new[]{0.0,1,0})}
                :new object[]{ReferenceFace(Document,new[]{0.0,0,1}),ReferenceFace(Document,new[]{0.0,0,-1})};
            case "plane-parallel": return new object[]{null,ReferenceVertex(Document,.04,.02,Second?0:.01)};
            case "plane-perpendicular": return new object[]{null,Second?(object)ReferenceVertex(Document,0,0,0)
                :Features(Document).Single(Feature=>Feature.Name=="ReferenceMidpoint")};
            default:
                Check(Recipe=="plane-projected","Unknown reference choice recipe "+Recipe);
                return new object[]{ProjectionSource(Document,Second),null};
        }
    }

    static IEnumerable<Action<IRefPlaneFeatureData>> ReferenceChoiceWrites(IModelDoc2 Document,string Recipe,bool Second)
    {
        if(Recipe!="plane-tangent") {
            yield return Data=> {
                var Entities=ReferenceChoiceEntities(Document,Recipe,Second);
                Check(Data.GetSelectionsCount()==Entities.Length,"Plane reference count differs");
                for(int Index=0;Index<Entities.Length;Index++) if(Entities[Index]!=null) Data.Reference[Index]=Entities[Index];
            };
            yield break;
        }
        yield return Data=>Data.ReversedReferenceDirection[0]=!Data.ReversedReferenceDirection[0];
        // the flips are relative to a side that SOLIDWORKS picks itself, so each is tried until the plane lands on the requested side
        const int Flip=(int)swRefPlaneReferenceConstraints_e.swRefPlaneReferenceConstraint_OptionFlip;
        const int ReferenceFlip=(int)swRefPlaneReferenceConstraints_e.swRefPlaneReferenceConstraint_OptionReferenceFlip;
        foreach(int Option in new[]{0,Flip,ReferenceFlip,Flip|ReferenceFlip})
            yield return Data=>Data.Constraint[0]=(int)swRefPlaneReferenceConstraints_e.swRefPlaneReferenceConstraint_Tangent|Option;
    }

    void ReferenceChoiceEdit(IModelDoc2 Document,IFeature Owner,string Recipe,int Code)
    {
        Check(ReferenceChoice(Owner,Recipe).Equals(1.0-Code),"Plane is not at its other choice before the edit");
        var Attempts=new List<string>();
        foreach(var Write in ReferenceChoiceWrites(Document,Recipe,Code==1)) {
            var Data=NativeCast<IRefPlaneFeatureData>(Owner.GetDefinition());
            Check(Data.AccessSelections(Document,null),"Access plane references for "+Recipe);
            bool Committed=false;
            try { Write(Data); Committed=Owner.ModifyDefinition(Data,Document,null); }
            finally { if(!Committed) Data.ReleaseSelectionAccess(); }
            Document.ClearSelection2(true); Rebuild(Document);
            bool Warning; int Error=Owner.GetErrorCode2(out Warning); double Actual=ReferenceChoice(Owner,Recipe);
            if(Committed && Error==0 && !Warning && Actual.Equals((double)Code)) return;
            Attempts.Add("committed "+Committed+" error "+Error+" choice "+Actual);
        }
        Check(false,"Plane choice "+Code+" of "+Recipe+" was not reached: "+string.Join("; ",Attempts));
    }
}
