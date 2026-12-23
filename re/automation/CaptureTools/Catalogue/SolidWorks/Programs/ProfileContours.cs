using System;
using System.Linq;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    object ProfileContours(ISketch Sketch)
    {
        return Array(Sketch.GetSketchContours()).Cast<ISketchContour>().Select(Contour =>
            Row("closed", Contour.IsClosed(), "segments",
                Array(Contour.GetSketchSegments()).Cast<ISketchSegment>().Select(Segment =>
                    Row("id", Segment.GetID(), "construction", Segment.ConstructionGeometry)).ToArray())).ToArray();
    }
}
