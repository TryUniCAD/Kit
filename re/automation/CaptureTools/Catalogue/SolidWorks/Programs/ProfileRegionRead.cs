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
        var Curve=(ICurve)Edge.GetCurve();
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
