// SPDX-License-Identifier: MIT
using System;
using System.Linq;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

public sealed partial class SolidWorksCapture
{
    internal static IModelDoc2 CreateDirectionPart(ISldWorks owned, string plane, bool reverse, double depthMm, double[][] profileMm)
    {
        if (owned == null)
            throw new ArgumentNullException("owned");
        if (plane != "Front Plane" && plane != "Top Plane" && plane != "Right Plane")
            throw new ArgumentException("Expected Front Plane, Top Plane or Right Plane.", "plane");
        if (!(depthMm >= 2 && depthMm <= 60))
            throw new ArgumentOutOfRangeException("depthMm", "Expected a blind depth from 2 to 60 mm.");
        CheckDirectionProfile(profileMm);

        string template = owned.GetUserPreferenceStringValue((int)swUserPreferenceStringValue_e.swDefaultTemplatePart);
        Check(!string.IsNullOrWhiteSpace(template), "Resolve the default SOLIDWORKS part template");
        var document = owned.INewDocument2(template, 0, 0, 0) as IModelDoc2;
        Check(document != null && document.GetType() == (int)swDocumentTypes_e.swDocPART, "Create a fresh SOLIDWORKS part");
        CheckDirectionTemplate(document);
        Units(document, (int)swUnitSystem_e.swUnitSystem_MMGS);

        var profile = CreateDirectionSketch(document, plane, profileMm);
        CreateDirectionBoss(document, profile, reverse, depthMm / 1000.0);
        return document;
    }

    static void CheckDirectionTemplate(IModelDoc2 document)
    {
        Check(string.IsNullOrEmpty(document.GetPathName()), "Expected an unsaved SOLIDWORKS part");
        Check(Array(document.GetConfigurationNames()).SequenceEqual(new object[] { "Default" }),
            "The default part template must contain only the Default configuration");
        var part = (IPartDoc)document;
        var equations = document.GetEquationMgr();
        Check(Array(part.GetBodies2((int)swBodyType_e.swAllBodies, false)).Length == 0
            && document.Extension.GetAnnotationCount() == 0 && !document.Extension.HasDesignTable()
            && (equations == null || equations.GetCount() == 0),
            "The default part template must be empty");
        var features = Features(document);
        Check(!features.Any(feature => feature.GetTypeName2() == "ProfileFeature" || feature.GetTypeName2() == "3DProfileFeature")
            && features.Where(feature => feature.GetTypeName2() == "RefPlane").Select(feature => feature.Name)
                .OrderBy(name => name, StringComparer.Ordinal).SequenceEqual(new[] { "Front Plane", "Right Plane", "Top Plane" }),
            "The default part template must have the three named datums and no authored sketches");
    }

    static IFeature CreateDirectionSketch(IModelDoc2 document, string plane, double[][] profileMm)
    {
        document.ClearSelection2(true);
        Check(document.Extension.SelectByID2(plane, "PLANE", 0, 0, 0, false, 0, null, 0), "Select " + plane);
        var manager = document.SketchManager;
        manager.InsertSketch(true);
        var sketch = manager.ActiveSketch as ISketch;
        Check(sketch != null, "Enter the direction profile sketch");

        var lines = new ISketchLine[profileMm.Length];
        for (int index = 0; index < lines.Length; index++)
        {
            var start = profileMm[index];
            var end = profileMm[(index + 1) % lines.Length];
            lines[index] = ExactLine(document, start[0] / 1000.0, start[1] / 1000.0, end[0] / 1000.0, end[1] / 1000.0) as ISketchLine;
            Check(lines[index] != null, "Create direction sketch line " + (index + 1));
        }

        for (int index = 0; index < lines.Length; index++)
        {
            var end = lines[index].IGetEndPoint2();
            var nextStart = lines[(index + 1) % lines.Length].IGetStartPoint2();
            Check(end != null && nextStart != null, "Read direction sketch corner " + (index + 1));
            if (!((int[])end.GetID()).SequenceEqual((int[])nextStart.GetID()))
                SketchRelation(document, "sgCOINCIDENT", end, nextStart);
        }

        document.ClearSelection2(true);
        manager.InsertSketch(true);
        var profile = (IFeature)sketch;
        profile.Name = "Sketch1";
        Rebuild(document);
        int supportType = 0;
        var support = sketch.GetReferenceEntity(ref supportType) as IFeature;
        var contours = Array(sketch.GetSketchContours()).Cast<ISketchContour>().ToArray();
        Check(document.GetActiveSketch2() == null && profile.Name == "Sketch1"
            && support != null && support.GetTypeName2() == "RefPlane" && support.Name == plane
            && contours.Length == 1 && contours[0].IsClosed() && sketch.GetSketchRegionCount() == 1
            && Array(contours[0].GetSketchSegments()).Length == lines.Length,
            "Expected one closed Sketch1 contour on " + plane);
        for (int index = 0; index < lines.Length; index++)
        {
            Check(IsDirectionPoint(lines[index].IGetStartPoint2(), profileMm[index])
                && IsDirectionPoint(lines[index].IGetEndPoint2(), profileMm[(index + 1) % lines.Length]),
                "Sketch1 changed the local endpoints of line " + (index + 1));
        }
        return profile;
    }

    static bool IsDirectionPoint(ISketchPoint point, double[] expectedMm)
    {
        const double toleranceMetres = 1e-9;
        return point != null && Math.Abs(point.X - expectedMm[0] / 1000.0) <= toleranceMetres
            && Math.Abs(point.Y - expectedMm[1] / 1000.0) <= toleranceMetres && Math.Abs(point.Z) <= toleranceMetres;
    }

    static void CreateDirectionBoss(IModelDoc2 document, IFeature profile, bool reverse, double depthMetres)
    {
        document.ClearSelection2(true);
        Check(profile.Select2(false, 0), "Select Sketch1 for the blind boss");
        const int blind = (int)swEndConditions_e.swEndCondBlind;
        const int sketchPlane = (int)swStartConditions_e.swStartSketchPlane;
        var boss = document.FeatureManager.FeatureExtrusion3(
            Sd: true, Flip: false, Dir: reverse, T1: blind, T2: blind, D1: depthMetres, D2: 0,
            Dchk1: false, Dchk2: false, Ddir1: false, Ddir2: false, Dang1: 0, Dang2: 0,
            OffsetReverse1: false, OffsetReverse2: false, TranslateSurface1: false, TranslateSurface2: false,
            Merge: true, UseFeatScope: false, UseAutoSelect: true, T0: sketchPlane, StartOffset: 0, FlipStartOffset: false);
        Check(boss != null, "Create Boss-Extrude1");
        boss.Name = "Boss-Extrude1";
        document.ClearSelection2(true);
        Rebuild(document);

        var definition = boss.GetDefinition() as IExtrudeFeatureData2;
        var part = (IPartDoc)document;
        Check(boss.Name == "Boss-Extrude1" && boss.GetTypeName2() == "Extrusion" && definition != null
            && !definition.BothDirections && !definition.IsThinFeature() && !definition.GetDraftWhileExtruding(true)
            && definition.FromType == sketchPlane && definition.GetEndCondition(true) == blind
            && definition.ReverseDirection == reverse && Math.Abs(definition.GetDepth(true) - depthMetres) <= 1e-10
            && Array(part.GetBodies2((int)swBodyType_e.swSolidBody, false)).Length == 1
            && Array(part.GetBodies2((int)swBodyType_e.swSheetBody, false)).Length == 0,
            "Expected Boss-Extrude1 to be a single solid blind extrusion with the requested direction and depth");
    }

    static void CheckDirectionProfile(double[][] profileMm)
    {
        if (profileMm == null || profileMm.Length < 5 || profileMm.Length > 8
            || profileMm.Any(point => point == null || point.Length != 2 || point.Any(value => double.IsNaN(value) || double.IsInfinity(value))))
            throw new ArgumentException("Expected five to eight finite [u, v] points in millimetres.", "profileMm");

        int count = profileMm.Length;
        var ends = profileMm.Skip(1).Concat(profileMm.Take(1)).ToArray();
        var weights = new double[count];
        for (int index = 0; index < count; index++)
        {
            var start = profileMm[index];
            var end = ends[index];
            if (DirectionDistance(start, end) < 2)
                throw new ArgumentException("Every profile edge must measure at least 2 mm.", "profileMm");
            for (int other = index + 2; other < count; other++)
            {
                if (index == 0 && other == count - 1)
                    continue;
                var otherStart = profileMm[other];
                var otherEnd = ends[other];
                if (DirectionSide(start, end, otherStart) * DirectionSide(start, end, otherEnd) <= 0
                    && DirectionSide(otherStart, otherEnd, start) * DirectionSide(otherStart, otherEnd, end) <= 0)
                    throw new ArgumentException("Expected a simple closed polygon.", "profileMm");
            }
            weights[index] = start[0] * end[1] - end[0] * start[1];
        }

        double area = weights.Sum() / 2;
        if (!(area >= 100) || double.IsInfinity(area))
            throw new ArgumentException("The profile must run counterclockwise and enclose at least 100 mm².", "profileMm");
        var centre = new[] { 0, 1 }.Select(axis =>
            weights.Select((weight, index) => (profileMm[index][axis] + ends[index][axis]) * weight).Sum() / (6 * area)).ToArray();
        if (!centre.All(value => Math.Abs(value) >= 5 && !double.IsInfinity(value))
            || Math.Abs(Math.Abs(centre[0]) - Math.Abs(centre[1])) < 1)
            throw new ArgumentException("The centroid must be offset by at least 5 mm on each axis, with absolute offsets differing by at least 1 mm.", "profileMm");

        var origin = new[] { 0.0, 0.0 };
        bool originInside = false;
        for (int index = 0; index < count; index++)
        {
            var start = profileMm[index];
            var end = ends[index];
            if ((start[1] > 0) != (end[1] > 0) && start[0] - start[1] * (end[0] - start[0]) / (end[1] - start[1]) > 0)
                originInside = !originInside;
            if (!(DirectionEdgeDistance(origin, start, end) >= 3 && DirectionEdgeDistance(centre, start, end) >= 3))
                throw new ArgumentException("Every edge must clear the origin and centroid by at least 3 mm.", "profileMm");
        }
        if (originInside || !IsDirectionAsymmetric(profileMm, ends, centre))
            throw new ArgumentException("Expected an asymmetric profile outside the origin.", "profileMm");
    }

    static double DirectionSide(double[] start, double[] end, double[] point)
    {
        return (end[0] - start[0]) * (point[1] - start[1]) - (end[1] - start[1]) * (point[0] - start[0]);
    }

    static double DirectionDistance(double[] left, double[] right)
    {
        double u = left[0] - right[0];
        double v = left[1] - right[1];
        return Math.Sqrt(u * u + v * v);
    }

    static double DirectionEdgeDistance(double[] point, double[] start, double[] end)
    {
        double u = end[0] - start[0];
        double v = end[1] - start[1];
        double projection = ((point[0] - start[0]) * u + (point[1] - start[1]) * v) / (u * u + v * v);
        double fraction = Math.Max(0, Math.Min(1, projection));
        return DirectionDistance(point, new[] { start[0] + fraction * u, start[1] + fraction * v });
    }

    static bool IsDirectionAsymmetric(double[][] points, double[][] ends, double[] centre)
    {
        var offsets = points.Select(point => new[] { point[0] - centre[0], point[1] - centre[1] }).ToArray();
        var axes = offsets.Concat(points.Zip(ends, (start, end) =>
            new[] { (start[0] + end[0]) / 2 - centre[0], (start[1] + end[1]) / 2 - centre[1] }));
        foreach (var axis in axes)
        {
            double length = Math.Sqrt(axis[0] * axis[0] + axis[1] * axis[1]);
            double u = axis[0] / length;
            double v = axis[1] / length;
            if (!offsets.Any(point =>
            {
                double along = point[0] * u + point[1] * v;
                var mirror = new[] { 2 * along * u - point[0], 2 * along * v - point[1] };
                return offsets.All(other => DirectionDistance(mirror, other) >= 1);
            }))
                return false;
        }
        for (int order = 2; order <= offsets.Length; order++)
        {
            double angle = 2 * Math.PI / order;
            double cosine = Math.Cos(angle);
            double sine = Math.Sin(angle);
            if (!offsets.Any(point => offsets.All(other => DirectionDistance(
                new[] { cosine * point[0] - sine * point[1], sine * point[0] + cosine * point[1] }, other) >= 1)))
                return false;
        }
        return true;
    }
}
