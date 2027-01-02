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
    static void CheckMirrorProgram(Dictionary<string,object> Program)
    {
        var Seed=MapValue(Program["seed"]);var Operation=MapValue(Program["operation"]);var Profile=MapValue(Program["profile"]);var Selector=MapValue(Operation["selector"]);
        double Width=NumberValue(Seed,"width_mm");
        Check(TextValue(Seed,"kind")=="block" && Width>=32 && Width<=48 && NumberValue(Seed,"depth_mm").Equals(20.0) && NumberValue(Seed,"height_mm").Equals(10.0),"Mirror requires its bounded written block seed");
        Check(TextValue(Operation,"effect")=="adds" && TextValue(Operation,"plane")=="YZ" && Operation["knit"] is bool && !(bool)Operation["knit"] && Operation["mirror_features"] is bool && !(bool)Operation["mirror_features"] && NumberValue(Operation,"scope_options").Equals(0.0) && Operation["thin"]==null,"Unsupported mirror operation options");
        Check(TextValue(Profile,"kind")=="rectangle" && TextValue(Profile,"support")=="plane" && NumberValue(Profile,"width_mm").Equals(Width) && NumberValue(Profile,"height_mm").Equals(20.0) && Array(Profile["origin_mm"]).Select(Convert.ToDouble).SequenceEqual(new[]{0.0,0.0,0.0}),"Mirror seed profile differs");
        Check(TextValue(Selector,"kind")=="single_seed_body" && TextValue(Selector,"seed_owner")=="SeedFeature" && TextValue(Selector,"body_name")=="SeedBody" && TextValue(Selector,"plane_owner")=="Right Plane" && Selector.Count==4 && TextValue(MapValue(Operation["end"]),"kind")=="mirror_plane","Mirror source selector differs");
    }

    void MirrorProgram(IModelDoc2 Document,Dictionary<string,object> Program)
    {
        CheckMirrorProgram(Program);
        Check(NumberValue(MapValue(Program["operation"]),"merge_result").Equals(0),"Mirror is built unmerged");
        var Bodies=Array((NativeCast<IPartDoc>(Document)).GetBodies2(0,false)).Cast<IBody2>().ToArray();Check(Bodies.Length==1,"Mirror requires exactly one original seed body");Bodies[0].Name="SeedBody";
        var SeedProfile=Features(Document).Single(Found=>Found.Name=="SeedProfile");var Seed=Features(Document).Single(Found=>Found.Name=="SeedFeature");
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="width_mm").Name="seed_width_mm";
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="height_mm").Name="seed_depth_mm";
        Dimensions(Seed).Single(Dimension=>Dimension.Name=="depth_mm").Name="seed_height_mm";
        var Plane=Features(Document).Single(Found=>Found.Name=="Right Plane");Check(Plane.GetTypeName2()=="RefPlane" && Plane.GetSpecificFeature2() is IRefPlane,"Mirror requires the original YZ reference plane");
        Document.ClearSelection2(true);Check(Plane.Select2(false,2),"Select original YZ mirror plane with mark2");
        var Selection=(NativeCast<ISelectionMgr>(Document.SelectionManager)).CreateSelectData();Selection.Mark=256;Check(Bodies[0].Select2(true,Selection),"Select only the original seed body with mark256");
        var Feature=NativeAs<IFeature>(Document.FeatureManager.InsertMirrorFeature2(true,false,false,false,0));
        Check(Feature!=null && Feature.GetTypeName2()=="MirrorSolid" && Feature.GetDefinition() is IMirrorSolidFeatureData,"Create typed unmerged mirror solid feature");Feature.Name="RecipeFeature";
        Document.ClearSelection2(true);Rebuild(Document);
        var Results=Array((NativeCast<IPartDoc>(Document)).GetBodies2(0,false)).Cast<IBody2>().ToArray();Check(Results.Length==2,"Unmerged mirror must produce two solid bodies");
        NameMirrorBodies(Results,NumberValue(MapValue(Program["seed"]),"width_mm"));
    }

    static void NameMirrorBodies(IBody2[] Results,double Width)
    {
        var Named=new HashSet<string>();
        foreach(var Body in Results) {
            var Bounds=MirrorBounds(Body);string Name=null;
            if(Math.Abs(Bounds[0])<1e-6 && Math.Abs(Bounds[3]-Width)<1e-6) Name="SeedBody";
            if(Math.Abs(Bounds[0]+Width)<1e-6 && Math.Abs(Bounds[3])<1e-6) Name="MirrorBody";
            Check(Name!=null && Named.Add(Name),"Mirror result must have two distinct semantic source/reflected bodies");Body.Name=Name;
        }
    }

    void MirrorMergeEdit(IModelDoc2 Document,IFeature Owner,bool Merge)
    {
        EditControl<IMirrorSolidFeatureData>(Document,Owner,"mirror.merge",Data=>Data.AccessSelections(Document,null),
            Data=>Data.ReleaseSelectionAccess(),Data=>Data.Merge=Merge,Data=>Data.Merge,Merge);
        Rebuild(Document);
        var Results=Array(NativeCast<IPartDoc>(Document).GetBodies2(0,false)).Cast<IBody2>().ToArray();
        Check(Results.Length==(Merge?1:2),"Mirror merge edit left "+Results.Length+" solid bodies");
        if(Merge) { Results[0].Name="SeedBody"; return; }
        for(int Index=0;Index<2;Index++) Results[Index].Name="Unnamed"+Index;
        var Profile=Features(Document).Single(Found=>Found.Name=="SeedProfile");
        NameMirrorBodies(Results,Dimensions(Profile).Single(Dimension=>Dimension.Name=="seed_width_mm").SystemValue*1000);
    }

    object MirrorReading(IModelDoc2 Document,IFeature Feature,IMirrorSolidFeatureData Mirror)
    {
        var Transform=Mirror.GetTransform();Check(Transform!=null,"Mirror must retain its native reflection transform");var Matrix=Transform.ArrayData as double[];Check(Matrix!=null && Matrix.Length==16,"Mirror transform must retain every native matrix value");
        var Plane=Features(Document).Single(Found=>Found.Name=="Right Plane");var Parent=Array(Feature.GetParents()).Cast<IFeature>().Single(Found=>Found.Name=="Right Plane");
        Check(Mirror.AccessSelections(Document,null),"Access original mirror seed body references");
        try {
            var Sources=Array(Mirror.PatternBodyArray).Cast<IBody2>().ToArray();
            return Row("kind","mirror_body","merge",Mirror.Merge,"knit",Mirror.KnitSurface,"pattern_body_count",Mirror.GetPatternBodyCount(),"pattern_body_names",Sources.Select(Body=>Body.Name).ToArray(),"transform_array",Matrix,
                "plane_owner_name",Plane.Name,"plane_owner_type",Plane.GetTypeName2(),"plane_is_reference",Plane.GetSpecificFeature2() is IRefPlane,"plane_parent_equality",app.IsSame(Parent,Plane),"source_body",ScaleSource(Document,Sources));
        } finally { Mirror.ReleaseSelectionAccess(); }
    }
}
