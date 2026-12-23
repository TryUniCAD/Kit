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
    const int MoveTranslation=1;

    static void CheckMoveProgram(Dictionary<string,object> Program)
    {
        var Seed=MapValue(Program["seed"]);
        var Operation=MapValue(Program["operation"]);
        var Profile=MapValue(Program["profile"]);
        var Selector=MapValue(Operation["selector"]);
        double Distance=NumberValue(Operation,"dx_mm");
        Check(TextValue(Seed,"kind")=="block" && NumberValue(Seed,"width_mm").Equals(40.0)
            && NumberValue(Seed,"depth_mm").Equals(20.0) && NumberValue(Seed,"height_mm").Equals(10.0),"Move requires the written semantic seed");
        Check(TextValue(Operation,"effect")=="keeps" && Distance>=5 && Distance<=20
            && Operation["copy"] is bool && !(bool)Operation["copy"] && Operation["thin"]==null,"Unsupported positive-X move geometry");
        var Rotation=Array(Operation["rotation_deg"]);
        Check(Rotation.Length==3 && Rotation.All(Value=>(Value is int || Value is long || Value is double || Value is decimal)
            && Convert.ToDouble(Value).Equals(0.0)) && NumberValue(Operation,"angle1_deg").Equals(0.0)
            && NumberValue(Operation,"angle2_deg").Equals(0.0),"Rotation is outside bounded move authoring");
        Check(TextValue(Profile,"kind")=="rectangle" && TextValue(Profile,"support")=="plane"
            && NumberValue(Profile,"width_mm").Equals(40.0) && NumberValue(Profile,"height_mm").Equals(20.0)
            && Array(Profile["origin_mm"]).Select(Convert.ToDouble).SequenceEqual(new[]{0.0,0.0,0.0}),"Move seed profile differs");
        Check(TextValue(Selector,"kind")=="single_seed_body" && TextValue(Selector,"seed_owner")=="SeedFeature"
            && TextValue(Selector,"body_name")=="SeedBody" && Selector.Count==3
            && TextValue(MapValue(Operation["end"]),"kind")=="translation","Unsupported semantic move body selector");
    }

    static int MoveBodyIndex(string[] Names)
    {
        Check(Names!=null && Names.Length==1 && Names[0]=="SeedBody","Body movement requires exactly the unique named seed body");
        return 0;
    }

    void MoveProgram(IModelDoc2 Document,Dictionary<string,object> Program)
    {
        CheckMoveProgram(Program);
        var Bodies=Array((NativeCast<IPartDoc>(Document)).GetBodies2(0,false)).Cast<IBody2>().ToArray();
        Check(Bodies.Length==1,"Move seed must have exactly one solid body");
        Bodies[0].Name="SeedBody";
        var SeedProfile=Features(Document).Single(Found=>Found.Name=="SeedProfile");
        var SeedFeature=Features(Document).Single(Found=>Found.Name=="SeedFeature");
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="width_mm").Name="seed_width_mm";
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="height_mm").Name="seed_depth_mm";
        Dimensions(SeedFeature).Single(Dimension=>Dimension.Name=="depth_mm").Name="seed_height_mm";
        var Body=Bodies[MoveBodyIndex(Bodies.Select(Found=>Found.Name).ToArray())];
        var Selection=(NativeCast<ISelectionMgr>(Document.SelectionManager)).CreateSelectData();
        Selection.Mark=1;
        Document.ClearSelection2(true);
        Check(Body.Select2(false,Selection),"Select exactly the semantic seed body with move mark");
        var Feature=NativeAs<IFeature>(Document.FeatureManager.InsertMoveCopyBody2(Millimetres(MapValue(Program["operation"]),"dx_mm"),0,0,0,0,0,0,0,0,0,false,1));
        Check(Feature!=null && Feature.GetTypeName2()=="MoveCopyBody" && Feature.GetDefinition() is IMoveCopyBodyFeatureData,
            "Create the typed positive-X movement feature");
        Feature.Name=TextValue(MapValue(Program["operation"]),"feature_name");
        Document.ClearSelection2(true);
        Rebuild(Document);
    }

    static object MoveReading(IModelDoc2 Document,IMoveCopyBodyFeatureData Move)
    {
        Check(Move.AccessSelections(NativeCast<ModelDoc2>(Document),null),"Access native movement source body references");
        try {
            int TransformType=Move.TransformType;
            var Bodies=Array(Move.Bodies).Cast<IBody2>().ToArray();
            return Row("kind","move_body","transform_type",TransformType,
                "translation_m",new[]{Move.TransformX,Move.TransformY,Move.TransformZ},
                "copy",Move.Copy,"number_of_copies",Move.NumberOfCopies,"body_count",Move.GetBodiesCount(),
                "body_names",Bodies.Select(Body=>Body.Name).ToArray(),
                "has_transform_reference",Move.TransformReferenceEntity!=null,"has_translation_vertex",Move.TranslateToVertex!=null,
                "rotation_origin_m",new[]{Move.RotationOriginX,Move.RotationOriginY,Move.RotationOriginZ});
        } finally { Move.ReleaseSelectionAccess(); }
    }
}
