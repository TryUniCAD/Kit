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
    static object ProfileEdgeRead(IEdge Edge)
    {
        var Curve=NativeCast<ICurve>(Edge.GetCurve());
        Check(Curve!=null,"Profile topology edge has no curve");
        var Parameters=Edge.GetCurveParams3();
        Check(Parameters!=null,"Profile topology edge has no parameterization");
        var Reading=Row("curve_type",Parameters.CurveType,"sense",Parameters.Sense,
            "start_api_xyz_m",Parameters.StartPoint,"end_api_xyz_m",Parameters.EndPoint,
            "u_min",Parameters.UMinValue,"u_max",Parameters.UMaxValue,
            "circle_parameters_m",null,"line_parameters_m",null);
        if(Curve.IsCircle()) Reading["circle_parameters_m"]=Curve.CircleParams;
        if(Curve.IsLine()) Reading["line_parameters_m"]=Curve.LineParams;
        return Reading;
    }

    static object[] ProfileLoopsRead(ILoop2 First)
    {
        var Loops=new List<object>();
        for(var Loop=First;Loop!=null;Loop=(ILoop2)Loop.GetNext()) {
            Check(Loops.Count<1024,"Profile topology loop traversal exceeded diagnostic bound");
            var Edges=Array(Loop.GetEdges()).Cast<IEdge>().ToArray();
            var Vertices=Array(Loop.GetVertices()).Cast<IVertex>().ToArray();
            Check(Edges.Length==Loop.GetEdgeCount() && Vertices.Length==Loop.GetVertexCount(),
                "Profile topology loop census differs");
            Loops.Add(Row("index",Loops.Count,"outer",Loop.IsOuter(),"singular",Loop.IsSingular(),
                "edge_count",Edges.Length,"edges",Edges.Select(ProfileEdgeRead).ToArray(),
                "vertex_count",Vertices.Length,"vertices_api_xyz_m",Vertices.Select(Vertex=>Vertex.GetPoint()).ToArray()));
        }
        return Loops.ToArray();
    }

    static double[] CrossProduct(double[] A,double[] B)
    {
        return new[]{A[1]*B[2]-A[2]*B[1],A[2]*B[0]-A[0]*B[2],A[0]*B[1]-A[1]*B[0]};
    }

    static double[] TurnAbout(double[] Point,double[] Center,double[] Axis,double Angle)
    {
        var Arm=Point.Zip(Center,(P,C)=>P-C).ToArray(); var Side=CrossProduct(Axis,Arm);
        double Along=Arm.Zip(Axis,(X,Y)=>X*Y).Sum()*(1-Math.Cos(Angle));
        return Enumerable.Range(0,3).Select(I=>Center[I]+Arm[I]*Math.Cos(Angle)+Side[I]*Math.Sin(Angle)+Axis[I]*Along).ToArray();
    }

    // each edge carries the area vector swept from the origin, so a closed loop sums to its own plane area
    static double RegionArea(ISketchRegion Region)
    {
        const double Tolerance=1e-8;
        Func<double[],double[],bool> Same=(A,B)=>A.Zip(B,(X,Y)=>Math.Abs(X-Y)).All(Delta=>Delta<Tolerance);
        var Open=Array(Region.GetEdges()).Cast<IEdge>().Select(Edge=> {
            var Curve=NativeCast<ICurve>(Edge.GetCurve()); var Parameters=Edge.GetCurveParams3();
            var Start=(double[])Parameters.StartPoint; var End=(double[])Parameters.EndPoint;
            var Swept=CrossProduct(Start,End).Select(Value=>Value/2).ToArray();
            if(!Curve.IsLine()) {
                Check(Curve.IsCircle(),"Region area supports line and circle edges only");
                var Circle=(double[])Curve.CircleParams; var Center=Circle.Take(3).ToArray(); var Axis=Circle.Skip(3).Take(3).ToArray();
                double Angle=Math.Abs(Parameters.UMaxValue-Parameters.UMinValue);
                double Turn=Same(TurnAbout(Start,Center,Axis,Angle),End)?1:-1;
                Check(Angle>0 && Angle<2*Math.PI+Tolerance && Same(TurnAbout(Start,Center,Axis,Turn*Angle),End),"Region arc ends differ from its angle");
                double Bulge=Turn*Circle[6]*Circle[6]*(Angle-Math.Sin(Angle))/2;
                Swept=Swept.Zip(Axis,(Value,Unit)=>Value+Bulge*Unit).ToArray();
            }
            return new { Start, End, Swept };
        }).ToList();
        Check(Open.Count>0 && Open.Count==Region.GetEdgesCount(),"Region area edge census differs");
        var Loops=new List<double>();
        while(Open.Count>0) {
            var First=Open[0]; Open.RemoveAt(0);
            var Cursor=First.End; var Total=First.Swept;
            while(!Same(Cursor,First.Start)) {
                var Next=Open.Where(Edge=>Same(Edge.Start,Cursor) || Same(Edge.End,Cursor)).ToArray();
                Check(Next.Length==1,"Region edges do not form simple closed loops");
                Open.Remove(Next[0]);
                bool Forward=Same(Next[0].Start,Cursor);
                Total=Total.Zip(Next[0].Swept,(A,B)=>Forward?A+B:A-B).ToArray();
                Cursor=Forward?Next[0].End:Next[0].Start;
            }
            Loops.Add(Math.Sqrt(Total.Sum(Value=>Value*Value)));
        }
        double Outer=Loops.Max();
        return Outer-(Loops.Sum()-Outer);
    }

    static object ProfileRegionRead(ISketchRegion Region)
    {
        var Edges=Array(Region.GetEdges()).Cast<IEdge>().ToArray();
        Check(Edges.Length==Region.GetEdgesCount(),"Profile topology region census differs");
        var Sketch=(ISketch)Region.Sketch;
        return Row("kind","region","model_to_sketch_transform",Sketch.ModelToSketchTransform.ArrayData,
            "edge_count",Edges.Length,"edges",Edges.Select(ProfileEdgeRead).ToArray(),
            "loops",ProfileLoopsRead((ILoop2)Region.GetFirstLoop()));
    }

    static object ProfileContourRead(ISketchContour Contour)
    {
        var Edges=Array(Contour.GetEdges()).Cast<IEdge>().ToArray();
        var Segments=Array(Contour.GetSketchSegments()).Cast<ISketchSegment>().ToArray();
        Check(Edges.Length==Contour.GetEdgesCount() && Segments.Length==Contour.GetSketchSegmentsCount(),
            "Profile topology contour census differs");
        var Sketch=(ISketch)Contour.Sketch;
        return Row("kind","contour","closed",Contour.IsClosed(),
            "model_to_sketch_transform",Sketch.ModelToSketchTransform.ArrayData,
            "edge_count",Edges.Length,"edges",Edges.Select(ProfileEdgeRead).ToArray(),
            "segment_count",Segments.Length,"segments",Segments.Select(Segment=>
                Row("id",Segment.GetID(),"type",Segment.GetType(),"construction",Segment.ConstructionGeometry)).ToArray());
    }

    static object ProfileTopologyRead(ISketch Sketch)
    {
        var Regions=Array(Sketch.GetSketchRegions()).Cast<ISketchRegion>().ToArray();
        var Contours=Array(Sketch.GetSketchContours()).Cast<ISketchContour>().ToArray();
        Check(Regions.Length==Sketch.GetSketchRegionCount() && Contours.Length==Sketch.GetSketchContourCount(),
            "Profile topology sketch census differs");
        int SupportType=0;
        var Support=Sketch.GetReferenceEntity(ref SupportType) as IFace2;
        return Row("schema","kit-profile-topology/1","status","measured",
            "coordinate_convention","API coordinates in metres; retain model-to-sketch transform for qualification",
            "region_count",Regions.Length,"regions",Regions.Select(ProfileRegionRead).ToArray(),
            "contour_count",Contours.Length,"contours",Contours.Select(ProfileContourRead).ToArray(),
            "support_face",Support==null?null:Row("area_m2",Support.GetArea(),"normal",Support.Normal,
                "loops",ProfileLoopsRead((ILoop2)Support.GetFirstLoop())));
    }

    static object SelectedProfileRead(IExtrudeFeatureData2 Extrude)
    {
        var Selected=Array(Extrude.Contours);
        Check(Selected.Length==Extrude.GetContoursCount(),"Selected profile topology census differs");
        var Readings=new List<object>();
        foreach(var Value in Selected) {
            var Region=Value as ISketchRegion;
            var Contour=Value as ISketchContour;
            Check(Region!=null || Contour!=null,"Selected profile has an unsupported native interface");
            Readings.Add(Region!=null?ProfileRegionRead(Region):ProfileContourRead(Contour));
        }
        return Row("schema","kit-selected-profile-topology/1","status","measured",
            "selection_count",Selected.Length,"selections",Readings.ToArray());
    }
}
