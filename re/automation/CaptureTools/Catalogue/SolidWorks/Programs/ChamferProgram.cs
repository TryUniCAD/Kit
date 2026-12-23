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
    const int AngleDistanceChamferType=1;

    static void CheckChamferProgram(Dictionary<string,object> Program)
    {
        var Seed=MapValue(Program["seed"]);
        var Operation=MapValue(Program["operation"]);
        var Selector=MapValue(Operation["selector"]);
        double Distance=NumberValue(Operation,"distance_mm");
        Check(TextValue(Seed,"kind")=="block" && NumberValue(Seed,"width_mm").Equals(40.0)
            && NumberValue(Seed,"depth_mm").Equals(20.0) && NumberValue(Seed,"height_mm").Equals(10.0),"Chamfer requires the written semantic seed");
        Check(TextValue(Operation,"effect")=="removes" && NumberValue(Operation,"angle_deg").Equals(45.0)
            && Distance>=.5 && Distance<=5,"Unsupported bounded chamfer geometry");
        Check(Operation["tangent_propagation"] is bool && !(bool)Operation["tangent_propagation"]
            && Operation["flipped"] is bool && !(bool)Operation["flipped"],"Unsupported chamfer flags");
        Check(TextValue(Selector,"kind")=="seed_max_uv_vertical" && TextValue(Selector,"seed_owner")=="SeedFeature"
            && Selector.Count==2,"Unsupported semantic chamfer selector");
    }

    void ChamferProgram(IModelDoc2 Document,Dictionary<string,object> Program)
    {
        CheckChamferProgram(Program);
        object PartObject=Document;
        var Bodies=Array(((IPartDoc)PartObject).GetBodies2(0,false)).Cast<IBody2>().ToArray();
        Check(Bodies.Length==1,"Chamfer seed must have exactly one solid body");
        Bodies[0].Name="SeedBody";
        var SeedProfile=Features(Document).Single(Found=>Found.Name=="SeedProfile");
        var SeedFeature=Features(Document).Single(Found=>Found.Name=="SeedFeature");
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="width_mm").Name="seed_width_mm";
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="height_mm").Name="seed_depth_mm";
        Dimensions(SeedFeature).Single(Dimension=>Dimension.Name=="depth_mm").Name="seed_height_mm";
        var Edge=FilletSelection(Array(Bodies[0].GetEdges()).Cast<IEdge>(),MapValue(Program["seed"]));
        Document.ClearSelection2(true);
        object SelectionObject=Document.SelectionManager;
        var Selection=((ISelectionMgr)SelectionObject).CreateSelectData();
        Selection.Mark=0;
        object EdgeObject=Edge;
        Check(((IEntity)EdgeObject).Select4(false,Selection),"Select unique semantic seed edge for chamfer");
        var Operation=MapValue(Program["operation"]);
        var Feature=Document.FeatureManager.InsertFeatureChamfer(0,AngleDistanceChamferType,
            Millimetres(Operation,"distance_mm"),Math.PI/4,0,0,0,0);
        Check(Feature!=null,"Create typed angle-distance chamfer");
        Feature.Name=TextValue(Operation,"feature_name");
        Document.ClearSelection2(true);
    }

    static object ChamferReading(IModelDoc2 Document,IChamferFeatureData2 Chamfer)
    {
        Check(Chamfer.AccessSelections(Document,null),"Access native chamfer topology references");
        try {
            var Selected=Array(Chamfer.Edges).Cast<IEdge>().ToArray();
            Check(Selected.Length==1,"Chamfer readback requires one selected semantic edge");
            var Edges=Selected.Select(Edge=> {
                var Endpoints=FilletEndpoints(Edge);
                return Endpoints==null?null:Endpoints.Select(Point=>Point.Select(Value=>Value*1000).ToArray()).ToArray();
            }).ToArray();
            return Row("kind","chamfer","type",Chamfer.Type,"distance1_m",Chamfer.GetEdgeChamferDistance(0),
                "distance2_m",Chamfer.GetEdgeChamferDistance(1),"angle_rad",Chamfer.EdgeChamferAngle,
                "equal_distance",Chamfer.EqualDistance,"flipped",Chamfer.GetIsFlipped(Selected[0]),
                "keep_features",Chamfer.KeepFeatures,"tangent_propagation",Chamfer.TangentPropagation,
                "selected_edges_mm",Edges);
        } finally { Chamfer.ReleaseSelectionAccess(); }
    }
}
