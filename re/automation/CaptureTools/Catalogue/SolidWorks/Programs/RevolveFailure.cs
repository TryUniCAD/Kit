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
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    const int BodyIntersect=15901, BodyCut=15902;

    static object[] RevolutionSelection(IModelDoc2 Document)
    {
        var Manager=NativeCast<ISelectionMgr>(Document.SelectionManager);
        return Enumerable.Range(1,Manager.GetSelectedObjectCount2(-1)).Select(Index=>(object)Row(
            "mark",Manager.GetSelectedObjectMark(Index),"type",Manager.GetSelectedObjectType3(Index,-1))).ToArray();
    }

    static double RevolutionVolume(IBody2 Body)
    {
        var Mass=Body.GetMassProperties(1.0) as double[];
        return Mass==null || Mass.Length<4?double.NaN:Mass[3]*1e9;
    }

    static object RevolutionBoolean(IBody2 Target,IBody2 Tool,int Operation)
    {
        int Code=0;
        var Results=Array(NativeCast<IBody2>(Target.Copy()).Operations2(Operation,Tool.Copy(),out Code)).Cast<IBody2>().ToArray();
        return Row("error_code",Code,"volumes_mm3",Results.Select(RevolutionVolume).ToArray());
    }

    Dictionary<string,object> RevolutionProbe(IModelDoc2 Document,IFeature Profile,object[] Selection,Func<bool,Feature> Revolve)
    {
        var Record=Row("selection",Selection);
        try {
            var Sketch=NativeCast<ISketch>(Profile.GetSpecificFeature2());
            Check(Sketch!=null,"Read revolution profile sketch");
            var Inverse=Sketch.ModelToSketchTransform.IInverse();
            Record["constraint_status"]=Sketch.GetConstrainedStatus();
            Record["region_count"]=Sketch.GetSketchRegionCount();
            Record["segments"]=Array(Sketch.GetSketchSegments()).Cast<ISketchSegment>().Select(Segment=> {
                var Line=NativeAs<ISketchLine>(Segment);
                return (object)Row("type",Segment.GetType(),"construction",Segment.ConstructionGeometry,
                    "start_world_mm",Line==null?null:Scale(Transform(V(Line.IGetStartPoint2()),Inverse),1000),
                    "end_world_mm",Line==null?null:Scale(Transform(V(Line.IGetEndPoint2()),Inverse),1000));
            }).ToArray();
            Record["relations"]=Array(Sketch.RelationManager.GetRelations(0)).Cast<ISketchRelation>().Select(Relation=>
                (object)Row("type",Relation.GetRelationType(),"entity_types",Relation.GetEntitiesType())).ToArray();
            var Dimensions=new List<object>();
            for(object Item=Profile.GetFirstDisplayDimension();Item!=null;Item=Profile.GetNextDisplayDimension(Item)) {
                var Dimension=NativeCast<IDimension>(NativeCast<IDisplayDimension>(Item).GetDimension2(0));
                Check(Dimension!=null,"Read revolution profile dimension");
                Dimensions.Add(Row("name",Dimension.Name,"value_mm",Dimension.SystemValue*1000,"driven_state",Dimension.DrivenState));
            }
            Record["dimensions"]=Dimensions;
            Record["body_volumes_mm3"]=Array(((IPartDoc)Document).GetBodies2(0,false)).Cast<IBody2>().Select(RevolutionVolume).ToArray();
            if(Revolve==null) return Record;
            Document.ClearSelection2(true);
            Check(Profile.Select2(false,0),"Reselect typed revolution profile");
            var Boss=Revolve(false);
            Record["boss_created"]=Boss!=null;
            if(Boss==null) return Record;
            var Tool=NativeCast<IBody2>(NativeCast<IFace2>(Array(Boss.GetFaces()).First()).GetBody());
            Check(Tool!=null,"Read revolution tool body");
            var Seeds=Array(((IPartDoc)Document).GetBodies2(0,false)).Cast<IBody2>().Where(Body=>Body.Name!=Tool.Name).ToArray();
            Record["tool_volume_mm3"]=RevolutionVolume(Tool);
            Record["seed_count"]=Seeds.Length;
            if(Seeds.Length!=1) return Record;
            Record["temporary_intersect"]=RevolutionBoolean(Seeds[0],Tool,BodyIntersect);
            Record["temporary_cut"]=RevolutionBoolean(Seeds[0],Tool,BodyCut);
        } catch(ExternalException Failure) {
            Record["probe_failure"]=Failure.ToString();
        } catch(InvalidComObjectException Failure) {
            Record["probe_failure"]=Failure.ToString();
        } catch(InvalidCastException Failure) {
            Record["probe_failure"]=Failure.ToString();
        } catch(InvalidOperationException Failure) {
            Record["probe_failure"]=Failure.ToString();
        } catch(ArgumentException Failure) {
            Record["probe_failure"]=Failure.ToString();
        }
        return Record;
    }
}
