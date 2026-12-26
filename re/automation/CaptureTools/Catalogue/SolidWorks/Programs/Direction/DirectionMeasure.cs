// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

public sealed partial class SolidWorksCapture
{
    const double DirectionLengthToleranceM = 1e-8;
    const double DirectionProfileToleranceMm = 1e-6;

    internal static Dictionary<string, object> MeasureDirectionPart(ISldWorks owned, IModelDoc2 doc, double[][] profileMm)
    {
        if (owned == null || doc == null) throw new ArgumentNullException(owned == null ? "owned" : "doc");
        Check(doc.GetType() == (int)swDocumentTypes_e.swDocPART,
            "Direction measurement requires an owned, reopened part");
        string path = doc.GetPathName();
        Check(!String.IsNullOrEmpty(path) && DirectionSame(owned, owned.GetOpenDocumentByName(path), doc),
            "Direction part must be open in the supplied SOLIDWORKS process");
        Check(profileMm != null && profileMm.Length >= 5 && profileMm.Length <= 8
            && profileMm.All(point => point != null && point.Length == 2 && point.All(DirectionFinite)),
            "Direction profile order requires five to eight finite sketch-local points");

        var features = Features(doc);
        var sketches = features.Where(feature => feature.GetTypeName2() == "ProfileFeature").ToArray();
        var bosses = features.Where(feature => feature.Name == "Boss-Extrude1").ToArray();
        Check(sketches.Length == 1 && sketches[0].Name == "Sketch1" && bosses.Length == 1,
            "Direction part requires one Sketch1 and one Boss-Extrude1");
        var profile = sketches[0];
        var boss = bosses[0];
        DirectionCheckFeature(profile);
        DirectionCheckFeature(boss);

        var sketch = SketchInterface<ISketch>(profile.GetSpecificFeature2());
        var definition = SketchInterface<IExtrudeFeatureData2>(boss.GetDefinition());
        Check(!sketch.Is3D() && sketch.GetSketchRegionCount() == 1,
            "Sketch1 must have one closed planar region");
        Check(definition.IsBaseExtrude() && !definition.IsThinFeature()
            && !definition.BothDirections && !definition.GetDraftWhileExtruding(true)
            && definition.FromType == (int)swExtrudeFrom_e.swExtrudeFrom_SketchPlane
            && definition.GetEndCondition(true) == (int)swEndConditions_e.swEndCondBlind,
            "Boss-Extrude1 must be an undrafted, one-sided blind solid boss starting on Sketch1");
        Check(definition.AccessSelections(doc, null), "Read the reopened direction and contour selections");
        try {
            object first, second;
            int firstType, secondType;
            Check(definition.GetDirectionReference(out first, out firstType, out second, out secondType) == 0
                && first == null && second == null && definition.GetContoursCount() == 0
                && Array(definition.Contours).Length == 0, "Direction control must use the entire sketch and no direction reference");
        } finally { definition.ReleaseSelectionAccess(); }
        var parents = Array(boss.GetParents()).OfType<IFeature>()
            .Where(feature => feature.GetTypeName2() == "ProfileFeature").ToArray();
        Check(parents.Length == 1 && DirectionSame(owned, parents[0], profile),
            "Boss-Extrude1 must use the measured Sketch1");

        int supportType = 0;
        var support = SketchInterface<IFeature>(sketch.GetReferenceEntity(ref supportType));
        Check(supportType == (int)swSelectType_e.swSelDATUMPLANES
            && support.GetTypeName2() == "RefPlane", "Sketch1 must be supported by a principal datum plane");
        string plane = support.Name;
        int axis = System.Array.IndexOf(new[] { "Right Plane", "Top Plane", "Front Plane" }, plane);
        Check(axis >= 0, "Unsupported Sketch1 datum: " + plane);

        var inverse = sketch.ModelToSketchTransform.IInverse();
        var mathUtility = SketchInterface<IMathUtility>(owned.GetMathUtility());
        var origin = DirectionWorldPoint(mathUtility, inverse, Vector(0, 0, 0));
        var normalPoint = DirectionWorldPoint(mathUtility, inverse, Vector(0, 0, 1));
        var normal = normalPoint.Zip(origin, (point, zero) => point - zero).ToArray();
        Check(origin.All(value => Math.Abs(value) <= DirectionLengthToleranceM)
            && Math.Abs(Math.Abs(normal[axis]) - 1) <= DirectionLengthToleranceM
            && normal.Where((value, index) => index != axis).All(value => Math.Abs(value) <= DirectionLengthToleranceM),
            "Sketch1 transform does not coincide with its named principal datum");

        var part = (IPartDoc)doc;
        var solids = Array(part.GetBodies2((int)swBodyType_e.swSolidBody, false));
        var surfaces = Array(part.GetBodies2((int)swBodyType_e.swSheetBody, false));
        Check(solids.Length == 1 && surfaces.Length == 0, "Direction part must contain one solid and zero surface bodies");
        var body = (IBody2)solids[0];

        double minimum = DirectionExtreme(body, axis, -1) - origin[axis];
        double maximum = DirectionExtreme(body, axis, 1) - origin[axis];
        bool startsAtMinimum = Math.Abs(minimum) <= DirectionLengthToleranceM && maximum > DirectionLengthToleranceM;
        bool startsAtMaximum = Math.Abs(maximum) <= DirectionLengthToleranceM && minimum < -DirectionLengthToleranceM;
        Check(startsAtMinimum || startsAtMaximum, "Rebuilt boss must extend from Sketch1 to exactly one side");
        double offset = startsAtMinimum ? maximum : minimum;
        double depth = Math.Abs(offset);
        bool reverse = offset * normal[axis] < 0;
        Check(reverse == definition.ReverseDirection && Math.Abs(depth - definition.GetDepth(true)) <= DirectionLengthToleranceM,
            "Rebuilt boss direction or depth disagrees with the saved blind extrusion definition");

        var mass = SketchInterface<double[]>(body.GetMassProperties(1.0));
        Check(mass.Length == 12 && mass.All(DirectionFinite) && mass[3] > 0
            && Math.Abs(mass[axis] - origin[axis] - offset / 2) <= DirectionLengthToleranceM,
            "Invalid world mass properties for the rebuilt blind boss");

        return Row("native_body_count", solids.Length, "surface_body_count", surfaces.Length,
            "volume_mm3", mass[3] * 1e9, "centre_of_mass_mm", Scale(mass.Take(3).ToArray(), 1000),
            "parameters", Row("sketch_plane", plane, "reverse_direction", reverse, "depth_mm", depth * 1000,
                "profile_mm", DirectionOrderedProfile(sketch, profileMm)));
    }

    static bool DirectionSame(ISldWorks owned, object left, object right)
    {
        return left != null && right != null && owned.IsSame(left, right) == (int)swObjectEquality.swObjectSame;
    }

    static void DirectionCheckFeature(IFeature feature)
    {
        bool warning;
        int error = feature.GetErrorCode2(out warning);
        Check(!feature.IsSuppressed() && error == 0 && !warning,
            feature.Name + " is suppressed or has a rebuild error or warning");
    }

    static bool DirectionFinite(double value)
    {
        return !Double.IsNaN(value) && !Double.IsInfinity(value);
    }

    static double[] DirectionWorldPoint(IMathUtility mathUtility, MathTransform inverse, double[] coordinates)
    {
        var point = SketchInterface<IMathPoint>(mathUtility.CreatePoint(coordinates));
        var world = point.IMultiplyTransform(inverse).ArrayData as double[];
        Check(world != null && world.Length == 3 && world.All(DirectionFinite), "Invalid Sketch1 world transform");
        return world;
    }

    static double DirectionExtreme(IBody2 body, int axis, double sign)
    {
        var direction = new double[3];
        direction[axis] = sign;
        double x, y, z;
        Check(body.GetExtremePoint(direction[0], direction[1], direction[2], out x, out y, out z)
            && DirectionFinite(x) && DirectionFinite(y) && DirectionFinite(z), "Cannot measure rebuilt boss extreme");
        return new[] { x, y, z }[axis];
    }

    static double[] DirectionLocalPoint(ISketchPoint point)
    {
        Check(point != null && DirectionFinite(point.X) && DirectionFinite(point.Y)
            && Math.Abs(point.Z) <= DirectionLengthToleranceM, "Invalid planar Sketch1 line endpoint");
        return new[] { point.X * 1000, point.Y * 1000 };
    }

    static bool DirectionNearPoint(double[] first, double[] second)
    {
        return Math.Abs(first[0] - second[0]) <= DirectionProfileToleranceMm
            && Math.Abs(first[1] - second[1]) <= DirectionProfileToleranceMm;
    }

    static double[][] DirectionOrderedProfile(ISketch sketch, double[][] requested)
    {
        var segments = Array(sketch.GetSketchSegments());
        Check(segments.Length == requested.Length, "Sketch1 line count differs from the profile order");
        var edges = segments.Select(item =>
        {
            var segment = (ISketchSegment)item;
            var line = SketchInterface<ISketchLine>(segment);
            Check(!segment.ConstructionGeometry, "Sketch1 must contain only profile lines");
            return new[] { DirectionLocalPoint(line.IGetStartPoint2()), DirectionLocalPoint(line.IGetEndPoint2()) };
        }).ToArray();

        var used = new HashSet<int>();
        var starts = new double[edges.Length][];
        var ends = new double[edges.Length][];
        for (int vertex = 0; vertex < requested.Length; vertex++)
        {
            var first = requested[vertex];
            var next = requested[(vertex + 1) % requested.Length];
            int match = -1;
            int start = 0;
            for (int index = 0; index < edges.Length; index++)
            {
                var edge = edges[index];
                bool forward = DirectionNearPoint(edge[0], first) && DirectionNearPoint(edge[1], next);
                bool backward = DirectionNearPoint(edge[1], first) && DirectionNearPoint(edge[0], next);
                if (!forward && !backward) continue;
                Check(match == -1 && forward != backward, "Ambiguous Sketch1 edge order");
                match = index;
                start = forward ? 0 : 1;
            }
            Check(match >= 0 && used.Add(match), "Cannot uniquely order the measured Sketch1 lines");
            starts[vertex] = edges[match][start];
            ends[vertex] = edges[match][1 - start];
        }
        for (int vertex = 0; vertex < starts.Length; vertex++)
            Check(DirectionNearPoint(ends[vertex], starts[(vertex + 1) % starts.Length]),
                "Measured Sketch1 lines do not form a closed polyline");
        return starts;
    }
}
