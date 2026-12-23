using System;
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    Dictionary<string,object> ReferenceEntity(IModelDoc2 Document,object Entity)
    {
        Check(Entity!=null,"Native reference selection is null");
        var RowValue=new Dictionary<string,object>();
        try {
            var Identity=Document.Extension.GetPersistReference3(Entity) as byte[];
            Check(Identity!=null && Identity.Length>0,"Native persistent reference unavailable");
            RowValue["persistent_reference"]=Convert.ToBase64String(Identity);
        } catch(Exception Error) { RowValue["persistent_reference_error"]=Error.ToString(); }
        var Face=Entity as IFace2; var Vertex=Entity as IVertex; var Edge=Entity as IEdge;
        var Feature=Entity as IFeature; var SketchPoint=Entity as ISketchPoint;
        if(Face!=null) {
            var Surface=(ISurface)Face.GetSurface();
            RowValue["kind"]="face"; RowValue["normal"]=Face.Normal;
            RowValue["area_mm2"]=Face.GetArea()*1e6;
            RowValue["bounds_m"]=Face.GetBox();
            RowValue["surface_kind"]=Surface.IsPlane()?"plane":Surface.IsCylinder()?"cylinder":"other";
            if(Surface.IsPlane()) RowValue["plane_params_m"]=Surface.PlaneParams;
            if(Surface.IsCylinder()) RowValue["cylinder_params_m"]=Surface.CylinderParams;
        } else if(Vertex!=null) { RowValue["kind"]="vertex"; RowValue["point_mm"]=Scale((double[])Vertex.GetPoint(),1000); }
        else if(Edge!=null) {
            RowValue["kind"]="edge";
            var Start=(IVertex)Edge.GetStartVertex(); var End=(IVertex)Edge.GetEndVertex();
            Check(Start!=null && End!=null,"Reference edge has no finite endpoints");
            RowValue["start_mm"]=Scale((double[])Start.GetPoint(),1000); RowValue["end_mm"]=Scale((double[])End.GetPoint(),1000);
        } else if(Feature!=null) {
            RowValue["kind"]="feature"; RowValue["name"]=Feature.Name; RowValue["type"]=Feature.GetTypeName2();
            var Plane=Feature.GetSpecificFeature2() as IRefPlane;
            if(Plane!=null) foreach(var Item in ReferenceTransform(Plane.Transform)) RowValue[Item.Key]=Item.Value;
            var Point=Feature.GetSpecificFeature2() as IRefPoint;
            if(Point!=null) RowValue["point_mm"]=Scale((double[])Point.GetRefPoint().ArrayData,1000);
        } else if(SketchPoint!=null) {
            RowValue["kind"]="sketch_point";
            var Sketch=(ISketch)SketchPoint.GetSketch();
            RowValue["point_mm"]=Scale(Transform(V(SketchPoint),Sketch.ModelToSketchTransform.IInverse()),1000);
        } else if(Entity is IRefPlane) {
            RowValue["kind"]="reference_plane";
            foreach(var Item in ReferenceTransform(((IRefPlane)Entity).Transform)) RowValue[Item.Key]=Item.Value;
        } else if(Entity is IRefPoint) {
            RowValue["kind"]="reference_point"; RowValue["point_mm"]=Scale((double[])((IRefPoint)Entity).GetRefPoint().ArrayData,1000);
        } else RowValue["kind"]=Entity.GetType().Name;
        return RowValue;
    }

    static Dictionary<string,object> ReferenceTransform(MathTransform Transform)
    {
        var Data=(double[])Transform.ArrayData;
        Check(Data.Length>=13,"Native reference transform is incomplete");
        return Row("transform",Data,"origin_mm",Scale(Data.Skip(9).Take(3).ToArray(),1000),
            "x_axis",Data.Take(3).ToArray(),"y_axis",Data.Skip(3).Take(3).ToArray(),"normal",Data.Skip(6).Take(3).ToArray());
    }

    Dictionary<string,object> ReadReference(IModelDoc2 Document,string Recipe)
    {
        var Feature=Features(Document).Single(Found=>Found.Name=="RecipeFeature");
        var Result=Row("name",Feature.Name,"type",Feature.GetTypeName2(),"parents",Array(Feature.GetParents()).Cast<IFeature>().Select(Parent=>Parent.Name).ToArray());
        var Definition=Feature.GetDefinition();
        if(Recipe=="ref-axis") {
            var Axis=Feature.GetSpecificFeature2() as IRefAxis; Check(Axis!=null,"Axis specific interface unavailable");
            Result["axis_endpoints_m"]=Axis.GetRefAxisParams();
            var Data=Definition as IRefAxisFeatureData; Check(Data!=null && Data.AccessSelections(Document,null),"Axis definition inaccessible");
            try {
                object Types; var Entities=Array(Data.GetSelections(out Types));
                Result["definition"]=Row("type",Data.Type,"selection_count",Data.GetSelectionsCount(),"selection_types",Types,
                    "references",Entities.Select(Entity=>ReferenceEntity(Document,Entity)).ToArray());
            } finally { Data.ReleaseSelectionAccess(); }
        } else if(Recipe=="ref-point" || Recipe=="ref-com") {
            var Point=Feature.GetSpecificFeature2() as IRefPoint; Check(Point!=null,"Point specific interface unavailable");
            Result["point_mm"]=Scale((double[])Point.GetRefPoint().ArrayData,1000);
            if(Recipe=="ref-point") {
                var Data=Definition as IRefPointFeatureData; Check(Data!=null && Data.AccessSelections(Document,null),"Point definition inaccessible");
                try { Result["definition"]=Row("type",Data.Type,"along_curve_option",Data.AlongCurveOption,"distance_m",Data.Distance,
                    "selection_count",Data.GetSelectionsCount(),"references",Array(Data.Selections).Select(Entity=>ReferenceEntity(Document,Entity)).ToArray()); }
                finally { Data.ReleaseSelectionAccess(); }
            }
        } else if(Recipe=="ref-csys") {
            var Data=Definition as ICoordinateSystemFeatureData; Check(Data!=null && Data.AccessSelections((ModelDoc2)Document,null),"Coordinate system definition inaccessible");
            try {
                foreach(var Item in ReferenceTransform(Data.Transform)) Result[Item.Key]=Item.Value;
                Result["definition"]=Row("origin_reference",ReferenceEntity(Document,Data.OriginEntity),
                    "x_references",Array(Data.XAxisEntities).Select(Entity=>ReferenceEntity(Document,Entity)).ToArray(),
                    "y_references",Array(Data.YAxisEntities).Select(Entity=>ReferenceEntity(Document,Entity)).ToArray(),
                    "z_references",Array(Data.ZAxisEntities).Select(Entity=>ReferenceEntity(Document,Entity)).ToArray(),
                    "x_flipped",Data.XFlipped,"y_flipped",Data.YFlipped,"z_flipped",Data.ZFlipped);
            } finally { Data.ReleaseSelectionAccess(); }
        } else if(Recipe=="ref-bounding-box") {
            var Data=Definition as IBoundingBoxFeatureData; Check(Data!=null && Data.AccessSelections(Document,null),"Bounding box definition inaccessible");
            try { Result["definition"]=Row("fit",Data.ReferenceFaceOrPlane,"include_hidden",Data.IncludeHiddenBodies,"include_surfaces",Data.IncludeSurfaces); }
            finally { Data.ReleaseSelectionAccess(); }
            var Sketches=new List<ISketch>();
            for(var Child=(IFeature)Feature.GetFirstSubFeature();Child!=null;Child=(IFeature)Child.GetNextSubFeature()) {
                var Sketch=Child.GetSpecificFeature2() as ISketch; if(Sketch!=null) Sketches.Add(Sketch);
            }
            var Direct=Feature.GetSpecificFeature2() as ISketch; if(Direct!=null) Sketches.Add(Direct);
            Check(Sketches.Count==1,"Bounding box lacks unique native sketch");
            var Source=Sketches.Single();
            Result["box_points_mm"]=Array(Source.GetSketchPoints2()).Cast<ISketchPoint>()
                .Select(Point=>Scale(Transform(V(Point),Source.ModelToSketchTransform.IInverse()),1000)).ToArray();
            Result["box_segments"]=Array(Source.GetSketchSegments()).Cast<ISketchSegment>().Select(Segment=>Row("type",Segment.GetType(),"construction",Segment.ConstructionGeometry,"length_mm",Segment.GetLength()*1000)).ToArray();
        } else if(Recipe=="ref-mate-reference") {
            var Mate=Feature.GetSpecificFeature2() as IMateReference; Check(Mate!=null,"Mate reference specific interface unavailable");
            Result["definition"]=Row("name",Mate.Name,"selection_count",Mate.ReferenceEntityCount,
                "references",Enumerable.Range(0,Mate.ReferenceEntityCount).Select(Index=>Row("index",Index,"mate_type",Mate.ReferenceType[Index],
                "alignment",Mate.ReferenceAlignment[Index],"entity_type",Mate.ReferenceEntityType[Index],"entity",ReferenceEntity(Document,Mate.ReferenceEntity2[Index]))).ToArray());
        } else {
            var Plane=Feature.GetSpecificFeature2() as IRefPlane; Check(Plane!=null,"Plane specific interface unavailable");
            foreach(var Item in ReferenceTransform(Plane.Transform)) Result[Item.Key]=Item.Value;
            var Data=Definition as IRefPlaneFeatureData; Check(Data!=null && Data.AccessSelections(Document,null),"Plane definition inaccessible");
            try {
                var Selections=Array(Data.Selections);
                Result["definition"]=Row("type",Data.Type,"type2",Data.Type2,"distance_m",Data.Distance,
                    "reverse_direction",Data.ReverseDirection,"selection_count",Data.GetSelectionsCount(),
                    "constraints",Enumerable.Range(0,Selections.Length).Select(Index=>Data.Constraint[Index]).ToArray(),
                    "references",Selections.Select(Entity=>ReferenceEntity(Document,Entity)).ToArray());
            } finally { Data.ReleaseSelectionAccess(); }
        }
        return Result;
    }

    Dictionary<string,object> MeasureReference(IModelDoc2 Document,string Recipe,string Label)
    {
        var Result=Measure(Document,Label,true);
        Result["reference"]=ReadReference(Document,Recipe);
        Result["surface_body_count"]=Array(((IPartDoc)Document).GetBodies2(1,false)).Length;
        var Body=ReferenceBody(Document); var Bounds=new double[6];
        for(int Index=0;Index<6;Index++) {
            var Direction=new double[3]; Direction[Index%3]=Index<3?-1:1;
            double X=0,Y=0,Z=0;
            Check(Body.GetExtremePoint(Direction[0],Direction[1],Direction[2],out X,out Y,out Z),"Measure exact body bound");
            Bounds[Index]=new[]{X,Y,Z}[Index%3]*1000;
        }
        Result["bounds_mm"]=Bounds;
        Result["parameter_bindings"]=Features(Document).SelectMany(Feature=>Dimensions(Feature)).Where(Dimension=>Dimension.Name.StartsWith("seed_") || Dimension.Name=="offset_mm" || Dimension.Name=="angle_deg")
            .Select(Dimension=>Row("name",Dimension.Name,"full_name",Dimension.FullName,"driven_state",Dimension.DrivenState,"system_value",Dimension.SystemValue)).ToArray();
        return Result;
    }
}
