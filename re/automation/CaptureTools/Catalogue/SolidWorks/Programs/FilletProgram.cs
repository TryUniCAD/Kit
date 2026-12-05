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
    const int FilletDefinitionId=1;
    const int ConstantRadiusFilletType=0;
    const int CircularFilletProfile=0;
    const int DefaultFilletOverflow=0;
    static void CheckFilletProgram(Dictionary<string,object> Program)
    {
        var Seed=MapValue(Program["seed"]);
        var Operation=MapValue(Program["operation"]);
        var Selector=MapValue(Operation["selector"]);
        double Radius=NumberValue(Operation,"radius_mm");
        Check(TextValue(Seed,"kind")=="block" && NumberValue(Seed,"width_mm").Equals(40.0)
            && NumberValue(Seed,"depth_mm").Equals(20.0) && NumberValue(Seed,"height_mm").Equals(10.0),"Fillet requires the written semantic seed");
        Check(TextValue(Operation,"effect")=="removes" && TextValue(Operation,"profile")=="circular"
            && Radius>=.5 && Radius<=5 && Operation["tangent_propagation"] is bool,"Unsupported bounded fillet geometry");
        Check(TextValue(Selector,"kind")=="seed_max_uv_vertical" && TextValue(Selector,"seed_owner")=="SeedFeature"
            && Selector.Count==2,"Unsupported semantic fillet selector");
    }

    static double[][] FilletEndpoints(IEdge Edge)
    {
        object FirstObject=Edge.GetStartVertex(), LastObject=Edge.GetEndVertex(), CurveObject=Edge.GetCurve();
        var First=FirstObject as IVertex;
        var Last=LastObject as IVertex;
        var Curve=CurveObject as ICurve;
        if(First==null || Last==null || Curve==null || !Curve.IsLine()) return null;
        return new[]{(double[])First.GetPoint(),(double[])Last.GetPoint()};
    }

    const double FilletPointToleranceMetres=1e-9;

    static bool FilletPoint(double[] Actual,double[] Expected)
    {
        return Actual.Length==3 && Expected.Length==3
            && Enumerable.Range(0,3).All(Index=>Math.Abs(Actual[Index]-Expected[Index])<=FilletPointToleranceMetres);
    }

    static bool FilletEdge(double[][] Endpoints,Dictionary<string,object> Seed)
    {
        if(Endpoints==null || Endpoints.Length!=2) return false;
        double Width=Millimetres(Seed,"width_mm"), Depth=Millimetres(Seed,"depth_mm"), Height=Millimetres(Seed,"height_mm");
        var First=new[]{Width,Depth,0.0};
        var Last=new[]{Width,Depth,Height};
        return (FilletPoint(Endpoints[0],First) && FilletPoint(Endpoints[1],Last))
            || (FilletPoint(Endpoints[1],First) && FilletPoint(Endpoints[0],Last));
    }

    static IEdge FilletSelection(IEnumerable<IEdge> Edges,Dictionary<string,object> Seed)
    {
        var Roster=Edges.ToArray();
        return Roster[FilletMatchIndex(Roster.Select(FilletEndpoints).ToArray(),Seed)];
    }

    static int FilletMatchIndex(double[][][] Edges,Dictionary<string,object> Seed)
    {
        var Matches=Enumerable.Range(0,Edges.Length).Where(Index=>FilletEdge(Edges[Index],Seed)).ToArray();
        Check(Matches.Length==1,"Semantic fillet edge must have exactly one topology match; found "+Matches.Length);
        return Matches[0];
    }

    void FilletProgram(IModelDoc2 Document,Dictionary<string,object> Program)
    {
        CheckFilletProgram(Program);
        object PartObject=Document;
        var Bodies=Array(((IPartDoc)PartObject).GetBodies2(0,false)).Cast<IBody2>().ToArray();
        Check(Bodies.Length==1,"Fillet seed must have exactly one solid body");
        Bodies[0].Name="SeedBody";
        var SeedProfile=Features(Document).Single(Found=>Found.Name=="SeedProfile");
        var SeedFeature=Features(Document).Single(Found=>Found.Name=="SeedFeature");
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="width_mm").Name="seed_width_mm";
        Dimensions(SeedProfile).Single(Dimension=>Dimension.Name=="height_mm").Name="seed_depth_mm";
        Dimensions(SeedFeature).Single(Dimension=>Dimension.Name=="depth_mm").Name="seed_height_mm";
        var Edge=FilletSelection(Array(Bodies[0].GetEdges()).Cast<IEdge>(),MapValue(Program["seed"]));
        var Operation=MapValue(Program["operation"]);
        Document.ClearSelection2(true);
        object SelectionObject=Document.SelectionManager;
        var Selection=((ISelectionMgr)SelectionObject).CreateSelectData();
        Selection.Mark=1;
        object EdgeObject=Edge;
        Check(((IEntity)EdgeObject).Select4(false,Selection),"Select unique semantic seed edge");
        object DefinitionObject=Document.FeatureManager.CreateDefinition(FilletDefinitionId);
        var Definition=DefinitionObject as ISimpleFilletFeatureData2;
        Check(Definition!=null && Definition.Initialize(ConstantRadiusFilletType),"Initialize typed constant-radius fillet");
        Definition.ConicTypeForCrossSectionProfile=CircularFilletProfile;
        Definition.AsymmetricFillet=false;
        Definition.CurvatureContinuous=false;
        Definition.IsMultipleRadius=false;
        Definition.ConstantWidth=false;
        Definition.RoundCorners=false;
        Definition.PropagateToTangentFaces=Convert.ToBoolean(Operation["tangent_propagation"]);
        Definition.OverflowType=DefaultFilletOverflow;
        Definition.DefaultRadius=Millimetres(Operation,"radius_mm");
        object FeatureObject=Document.FeatureManager.CreateFeature(Definition);
        var Feature=FeatureObject as IFeature;
        Check(Feature!=null,"Create typed semantic-edge fillet");
        Feature.Name=TextValue(Operation,"feature_name");
        Document.ClearSelection2(true);
    }

    static object FilletReading(IModelDoc2 Document,ISimpleFilletFeatureData2 Fillet)
    {
        Check(Fillet.AccessSelections(Document,null),"Access native fillet topology references");
        try {
            var Edges=Array(Fillet.Edges).Cast<IEdge>().Select(Edge=> {
                var Endpoints=FilletEndpoints(Edge);
                return Endpoints==null?null:Endpoints.Select(Point=>Point.Select(Value=>Value*1000).ToArray()).ToArray();
            }).ToArray();
            return Row("kind","fillet","type",Fillet.Type,"radius_m",Fillet.DefaultRadius,
                "overflow_type",Fillet.OverflowType,"profile_type",Fillet.ConicTypeForCrossSectionProfile,"asymmetric",Fillet.AsymmetricFillet,
                "curvature_continuous",Fillet.CurvatureContinuous,"multiple_radius",Fillet.IsMultipleRadius,
                "constant_width",Fillet.ConstantWidth,"tangent_propagation",Fillet.PropagateToTangentFaces,
                "selected_edges_mm",Edges);
        } finally { Fillet.ReleaseSelectionAccess(); }
    }
}
