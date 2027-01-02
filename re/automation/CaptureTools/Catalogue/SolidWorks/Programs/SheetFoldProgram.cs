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
    static bool IsSheetFoldProgram(Dictionary<string,object> Program)
    {
        object Value; return Program.TryGetValue("operation",out Value) && TextValue(MapValue(Value),"kind")=="sheet_fold_operation";
    }
    static void CheckSheetFoldCase(Dictionary<string,object> Case)
    {
        var Options=MapValue(Case["options"]); var Program=MapValue(Options["program"]); var Seed=MapValue(Program["seed"]);
        var Profile=MapValue(Program["profile"]); var Op=MapValue(Program["operation"]); string Recipe=TextValue(Case,"recipe"); bool Fold=Recipe=="sm-fold";
        Check((Fold || Recipe=="sm-unfold") && MapValue(Case["parameters"]).Count==0 && Options.Count==4
            && TextValue(Options,"basis")=="XY" && Options["direction"] is int && (int)Options["direction"]==1 && TextValue(Options,"variant")=="baseline"
            && Program.Keys.OrderBy(Key=>Key).SequenceEqual(new[]{"bindings","edits","operation","profile","recipe_sha256","schema","seed","variants"})
            && Program["schema"] is int && (int)Program["schema"]==1 && TextValue(Program,"recipe_sha256")== (Fold?"ff656fd708afdfba43f06cc3f54e5e5c66efb956de05baf3a9b94a8862818c4b":"0728b7815baeb00c6765d2988942cccef94e0a670cb1aa4861402166eb282c3c")
            && Seed.Count==3 && TextValue(Seed,"kind")=="edge_flange" && TextValue(Seed,"source_sha256")=="ef589b8dc8116088f7d9ee10466555a0e8249669aa22b5e45802d30b3918e893"
            && TextValue(Seed,"sheet_sha256")=="1890d8ea4e4ea79b698fecdd53f99a51e73cbf0ad6b13beb3fcfe50376c72bad"
            && Profile.Count==3 && TextValue(Profile,"kind")=="sheet_rectangle" && NumberValue(Profile,"width_mm").Equals(40) && NumberValue(Profile,"height_mm").Equals(20)
            && Op.Count==4 && TextValue(Op,"kind")=="sheet_fold_operation" && TextValue(Op,"mode")== (Fold?"fold":"unfold") && TextValue(Op,"effect")=="none"
            && TextValue(Op,"feature_name")== (Fold?"FoldFeature":"UnfoldFeature") && MapValue(Program["bindings"]).Count==0
            && Array(Program["edits"]).Length==0 && Array(Program["variants"]).Length==0,"Invalid sheet fold contract");
    }
    void SheetFoldBuild(IModelDoc2 Document,Dictionary<string,object> Program)
    {
        SheetEdgeFlangeBuild(Document); var Before=new HashSet<string>(Features(Document).Select(Feature=>Feature.Name));
        var Bends=Features(Document).Where(Feature=>Feature.GetTypeName2()=="OneBend").ToArray();
        Check(Bends.Length==1,"Find unique native source bend"); Bends[0].Name="SeedBend";
        var Face=ReferenceFace(Document,new[]{0.0,0,-1}); var Selection=NativeCast<ISelectionMgr>(Document.SelectionManager).CreateSelectData(); Selection.Mark=1;
        Document.ClearSelection2(true); Check(NativeCast<IEntity>(Face).Select4(false,Selection) && Bends[0].Select2(true,4),"Select unfold fixed face and bend");
        Document.InsertSheetMetalUnfold(); Rebuild(Document);
        var Unfolds=Features(Document).Where(Feature=>!Before.Contains(Feature.Name) && Feature.GetTypeName2()=="UnFold").ToArray();
        Check(Unfolds.Length==1 && Unfolds[0].GetDefinition() is IFoldsFeatureData,"Create typed unfold feature"); Unfolds[0].Name="UnfoldFeature";
        if(TextValue(MapValue(Program["operation"]),"mode")=="fold") {
            Before=new HashSet<string>(Features(Document).Select(Feature=>Feature.Name));
            Face=ReferenceFace(Document,new[]{0.0,0,-1},"RecipeFeature"); Selection=NativeCast<ISelectionMgr>(Document.SelectionManager).CreateSelectData(); Selection.Mark=1;
            Document.ClearSelection2(true); Check(Unfolds[0].Select2(false,0) && NativeCast<IEntity>(Face).Select4(true,Selection) && Bends[0].Select2(true,4),"Select unfold, fixed face and same bend for fold");
            Document.InsertSheetMetalFold(); Rebuild(Document);
            var Folds=Features(Document).Where(Feature=>!Before.Contains(Feature.Name) && Feature.GetTypeName2()=="Fold").ToArray();
            Check(Folds.Length==1 && Folds[0].GetDefinition() is IFoldsFeatureData,"Create typed fold feature"); Folds[0].Name="FoldFeature";
        }
        Document.ClearSelection2(true); Rebuild(Document);
    }
    object SheetFoldReading(IModelDoc2 Document,string OwnerName)
    {
        var Tree=Features(Document); var Owner=Tree.Single(Feature=>Feature.Name==OwnerName); var Bend=Tree.Single(Feature=>Feature.Name=="SeedBend");
        var Data=NativeAs<IFoldsFeatureData>(Owner.GetDefinition()); Check(Data!=null && Data.AccessSelections(Document,null),"Access fold references");
        try {
            var Face=NativeAs<IFace2>(Data.FixedFace); var Bends=Array(Data.Bends).Cast<IFeature>().ToArray();
            Check(Face!=null && Bends.Length==Data.IGetBendsCount(),"Read fold fixed face and bend roster");
            var Parent=Face.GetFeature() as IFeature;
            return Row("fixed_face",Row("normal",Face.Normal,"area_mm2",Face.GetArea()*1e6,
                "plane_params_m",NativeCast<ISurface>(Face.GetSurface()).PlaneParams,"owner_name",Parent==null?null:Parent.Name),
                "bend_names",Bends.Select(Item=>Item.Name).ToArray(),"bend_equalities",Bends.Select(Item=>app.IsSame(Item,Bend)).ToArray());
        } finally { Data.ReleaseSelectionAccess(); }
    }
    // an edge shared by two coplanar faces is interior, and collinear boundary edges join into one outline side
    static List<double[][]> CoplanarOutline(IFace2[] Faces)
    {
        var Edges=Faces.SelectMany(Face=>Array(Face.GetEdges()).Cast<IEdge>()).Select(Edge=> {
            var Ends=FilletEndpoints(Edge);
            Check(Ends!=null,"Coplanar outline must have linear edges");
            return Ends;
        }).ToArray();
        Func<double[][],double[][],bool> Same=(A,B)=>(ReferenceNear(A[0],B[0]) && ReferenceNear(A[1],B[1])) || (ReferenceNear(A[0],B[1]) && ReferenceNear(A[1],B[0]));
        var Outline=Edges.Where(Edge=>Edges.Count(Other=>Same(Edge,Other))==1).ToList();
        for(int First=0;First<Outline.Count;First++)
            for(int Last=First+1;Last<Outline.Count;Last++) {
                var A=Outline[First]; var B=Outline[Last];
                int Side=ReferenceNear(A[0],B[0]) || ReferenceNear(A[0],B[1])?0:ReferenceNear(A[1],B[0]) || ReferenceNear(A[1],B[1])?1:-1;
                if(Side<0) continue;
                var Shared=A[Side]; var Start=A[1-Side]; var End=ReferenceNear(B[0],Shared)?B[1]:B[0];
                double Whole=OutlineLength(Start,End);
                if(Math.Abs(OutlineLength(Start,Shared)+OutlineLength(Shared,End)-Whole)>1e-9) continue;
                Outline[First]=new[]{Start,End}; Outline.RemoveAt(Last); Last=First;
            }
        return Outline;
    }
    static double OutlineLength(double[] A,double[] B)
    {
        return Math.Sqrt(A.Zip(B,(Left,Right)=>(Left-Right)*(Left-Right)).Sum());
    }
    Dictionary<string,object> SheetUnfoldMeasure(IModelDoc2 Document,string Label)
    {
        var Reading=SheetEdgeFlangeMeasure(Document,Label);
        var Top=ReferenceFaces(Document,new[]{0.0,0,1});
        Reading["unfold_outline"]=Row("area_mm2",Top.Sum(Face=>Face.GetArea())*1e6,"face_count",Top.Length,
            "edges",CoplanarOutline(Top).Select(Ends=>Ends.Select(Point=>Point.Select(Value=>Value*1000).ToArray()).ToArray()).ToArray());
        Reading["unfold"]=SheetFoldReading(Document,"UnfoldFeature"); return Reading;
    }
    Dictionary<string,object> SheetFoldMeasure(IModelDoc2 Document,string Label)
    {
        var Reading=SheetEdgeFlangeMeasure(Document,Label); Reading["fold"]=SheetFoldReading(Document,"FoldFeature");
        var Fold=Features(Document).Single(Feature=>Feature.Name=="FoldFeature"); Check(!Fold.IsSuppressed(),"Fold must be active");
        Dictionary<string,object> Unfolded=null;
        try { Check(Fold.SetSuppression2(0,1,null),"Temporarily suppress fold"); Rebuild(Document); Unfolded=SheetUnfoldMeasure(Document,"unfolded intermediate"); }
        finally { Check(Fold.SetSuppression2(1,1,null),"Restore fold"); Rebuild(Document); }
        Check(!Fold.IsSuppressed(),"Fold restoration failed"); Reading["unfolded"]=Unfolded; return Reading;
    }
}
