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
    static void CheckShellProgram(Dictionary<string,object> Program)
    {
        var Seed=MapValue(Program["seed"]);
        var Operation=MapValue(Program["operation"]);
        var Profile=MapValue(Program["profile"]);
        var Selector=MapValue(Operation["selector"]);
        double Wall=NumberValue(Operation,"thickness_mm");
        Check(TextValue(Seed,"kind")=="block" && NumberValue(Seed,"width_mm").Equals(40.0)
            && NumberValue(Seed,"depth_mm").Equals(20.0) && NumberValue(Seed,"height_mm").Equals(10.0),"Shell requires the written semantic seed");
        Check(TextValue(Operation,"effect")=="removes" && Wall>=.5 && Wall<=3
            && Operation["outward"] is bool && !(bool)Operation["outward"] && Operation["thin"]==null,"Unsupported bounded inward shell geometry");
        Check(TextValue(Profile,"kind")=="rectangle" && TextValue(Profile,"support")=="plane"
            && NumberValue(Profile,"width_mm").Equals(40.0) && NumberValue(Profile,"height_mm").Equals(20.0)
            && Array(Profile["origin_mm"]).Select(Convert.ToDouble).SequenceEqual(new[]{0.0,0.0,0.0}),"Shell seed profile differs");
        Check(TextValue(Selector,"kind")=="seed_top_plane" && TextValue(Selector,"seed_owner")=="SeedFeature"
            && Selector.Count==2 && TextValue(MapValue(Operation["end"]),"kind")=="removed_face","Unsupported semantic shell selector");
    }

    void ShellProgram(IModelDoc2 Document,Dictionary<string,object> Program)
    {
        CheckShellProgram(Program);
        var Bodies=Array((NativeCast<IPartDoc>(Document)).GetBodies2(0,false)).Cast<IBody2>().ToArray();
        Check(Bodies.Length==1,"Shell seed must have exactly one solid body");
        Bodies[0].Name="SeedBody";
        var SeedProfile=Features(Document).Single(Found=>Found.Name=="SeedProfile");
        var SeedFeature=Features(Document).Single(Found=>Found.Name=="SeedFeature");
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="width_mm").Name="seed_width_mm";
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="height_mm").Name="seed_depth_mm";
        Dimensions(SeedFeature).Single(Dimension=>Dimension.Name=="depth_mm").Name="seed_height_mm";
        var Faces=Array(Bodies[0].GetFaces()).Cast<IFace2>().ToArray();
        var Face=Faces[HoleFaceIndex(Faces.Select(HoleFacePoints).ToArray(),MapValue(Program["seed"]))];
        var Selection=(NativeCast<ISelectionMgr>(Document.SelectionManager)).CreateSelectData();
        Selection.Mark=1;
        Document.ClearSelection2(true);
        Check((NativeCast<IEntity>(Face)).Select4(false,Selection),"Select unique semantic shell top face with removal mark");
        var Before=Features(Document).Select(Feature=>Feature.Name).ToArray();
        Check(Before.Distinct().Count()==Before.Length,"Shell requires unique preexisting feature identities");
        Document.InsertFeatureShell(Millimetres(MapValue(Program["operation"]),"thickness_mm"),false);
        var Added=Features(Document).Where(Feature=>!Before.Contains(Feature.Name)).ToArray();
        Check(Added.Length==1 && Added[0].GetTypeName2()=="Shell" && Added[0].GetDefinition() is IShellFeatureData,"Shell creation requires exactly one new typed feature");
        Added[0].Name=TextValue(MapValue(Program["operation"]),"feature_name");
        Document.ClearSelection2(true);
        Rebuild(Document);
    }

    static object ShellReading(IModelDoc2 Document,IShellFeatureData Shell)
    {
        Check(Shell.AccessSelections(Document,null),"Access native shell removed face references");
        try {
            var Faces=Array(Shell.FacesRemoved).Cast<IFace2>().ToArray();
            var Removed=Faces.Select(Face=>{
                var Body=NativeAs<IBody2>(Face.GetBody());
                var Points=HoleFacePoints(Face);
                return Row("body_name",Body==null?null:Body.Name,"normal",Face.Normal,
                    "points_mm",Points==null?null:Points.Select(Point=>Point.Select(Value=>Value*1000).ToArray()).ToArray());
            }).ToArray();
            return Row("kind","shell","direction",Shell.Direction,"thickness_m",Shell.Thickness,
                "removed_face_count",Shell.FacesRemovedCount,"removed_faces",Removed,
                "multiple_thickness_count",Shell.GetMultipleThicknessFacesCount(),
                "multiple_thickness_faces",Array(Shell.MultipleThicknessFaces).Length);
        } finally { Shell.ReleaseSelectionAccess(); }
    }
}
