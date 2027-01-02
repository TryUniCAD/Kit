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
using SolidWorks.Interop.swconst;

public sealed partial class SolidWorksCapture
{
    sealed class RecipeControl
    {
        public readonly string Parameter, Field;
        readonly double lower, upper;
        readonly double[] choices;
        public RecipeControl(string parameter,string field,double lower,double upper)
        {
            Parameter=parameter; Field=field; this.lower=lower; this.upper=upper;
        }
        public RecipeControl(string parameter,string field,double[] choices)
        {
            Parameter=parameter; Field=field; this.choices=choices;
        }
        public bool Allows(double Value) { return choices==null?Value>=lower && Value<=upper:choices.Contains(Value); }
    }

    static readonly Dictionary<string,RecipeControl> RecipeControls=new Dictionary<string,RecipeControl> {
        {"combine-add",new RecipeControl("operation_code","combine.operation",new[]{0.0,1,2})},
        {"combine-subtract",new RecipeControl("operation_code","combine.operation",new[]{0.0,1,2})},
        {"combine-common",new RecipeControl("operation_code","combine.operation",new[]{0.0,1,2})},
        {"delete-body",new RecipeControl("keep_bodies","delete_body.keep",new[]{0.0,1})},
        {"chamfer-face-face",new RecipeControl("distance_mm","face_chamfer.distance",.5,4)},
        {"chamfer-offset-face",new RecipeControl("distance_mm","face_chamfer.distance",.5,4)},
        {"chamfer-distance-distance",new RecipeControl("distance1_mm","chamfer.distance1",2.5,5)},
        {"chamfer-vertex",new RecipeControl("distance1_mm","vertex_chamfer.distance1",.5,4)},
        {"fillet-face",new RecipeControl("radius_mm","fillet.radius",.5,4)},
        {"fillet-asymmetric",new RecipeControl("radius_mm","fillet.radius",.5,3.5)},
        {"curve-helix",new RecipeControl("height_mm","helix.height",4,20)},
        {"curve-helix-revolution",new RecipeControl("pitch_mm","helix.pitch",1,4)},
        {"curve-spiral",new RecipeControl("pitch_mm","spiral.pitch",3,8)},
        {"curve-composite",new RecipeControl("first_source","composite.first_source",new[]{0.0,1})},
        {"curve-ref-points",new RecipeControl("point_count","point_curve.points",new[]{2.0,3})},
        {"delete-face",new RecipeControl("face_option","delete_face.option",new[]{0.0,2})},
        {"delete-fill-face",new RecipeControl("face_option","delete_face.option",new[]{0.0,2})},
        {"delete-patch-face",new RecipeControl("face_option","delete_face.option",new[]{0.0,1})},
        {"plane-coincident",new RecipeControl("reference_choice","reference.choice",new[]{0.0,1})},
        {"plane-mid",new RecipeControl("reference_choice","reference.choice",new[]{0.0,1})},
        {"plane-parallel",new RecipeControl("reference_choice","reference.choice",new[]{0.0,1})},
        {"plane-perpendicular",new RecipeControl("reference_choice","reference.choice",new[]{0.0,1})},
        {"plane-tangent",new RecipeControl("reference_choice","reference.choice",new[]{0.0,1})},
        {"plane-projected",new RecipeControl("reference_choice","reference.choice",new[]{0.0,1})},
    };

    static int ControlCount(string Recipe) { return RecipeControls.ContainsKey(Recipe)?1:0; }

    static bool SameProgram(Dictionary<string,object> Program,object Other,string Parameter=null,object Value=null)
    {
        var Expected=Program.Where(Item=>Item.Key!="edits" && Item.Key!="variants").ToDictionary(Item=>Item.Key,Item=>Item.Value);
        if(Parameter!=null) {
            var Operation=new Dictionary<string,object>(MapValue(Expected["operation"]));
            Operation[Parameter]=Value;
            Expected["operation"]=Operation;
        }
        return Json.Serialize(Expected)==Json.Serialize(Other);
    }

    static void CheckUnitVariant(Dictionary<string,object> Case)
    {
        var Options=MapValue(Case["options"]); var Program=MapValue(Options["program"]);
        string Units=TextValue(Options,"variant");
        Check(Options.Count==4 && TextValue(Options,"basis")=="XY" && Options["direction"] is int && (int)Options["direction"]==1
            && (Units=="baseline" || Units=="units-inch"),"Invalid recipe case scope");
        var Variants=Array(Program["variants"]).Select(MapValue).ToArray();
        Check(Variants.Length<=(Units=="baseline"?1:0),"Invalid recipe variant roster");
        foreach(var Variant in Variants) {
            var VariantOptions=MapValue(Variant["options"]);
            Check(Variant.Count==4 && TextValue(Variant,"name")=="units-inch"
                && Json.Serialize(Variant["parameters"])==Json.Serialize(Case["parameters"])
                && VariantOptions.Count==3 && TextValue(VariantOptions,"variant")=="units-inch" && TextValue(VariantOptions,"basis")=="XY"
                && VariantOptions["direction"] is int && (int)VariantOptions["direction"]==1
                && SameProgram(Program,Variant["program"]),"Unit variant changes more than the display units");
        }
    }

    static void CheckControlCase(Dictionary<string,object> Case)
    {
        CheckUnitVariant(Case);
        string Recipe=TextValue(Case,"recipe");
        var Program=MapValue(MapValue(Case["options"])["program"]); var Operation=MapValue(Program["operation"]);
        var Parameters=MapValue(Case["parameters"]); var Bindings=MapValue(Program["bindings"]);
        var Edits=Array(Program["edits"]).Select(MapValue).ToArray();
        int Count=ControlCount(Recipe);
        Check(Parameters.Count==Count && Bindings.Count==Count && Edits.Length==Count,"Recipe control roster differs");
        if(Count==0) return;
        var Control=RecipeControls[Recipe]; var Binding=MapValue(Bindings[Control.Parameter]);
        double Current=NumberValue(Parameters,Control.Parameter);
        Check(Control.Allows(Current) && NumberValue(Operation,Control.Parameter).Equals(Current) && Binding.Count==2
            && TextValue(Binding,"owner")==TextValue(Operation,"feature_name") && TextValue(Binding,"field")==Control.Field,"Invalid recipe control");
        var Edit=Edits[0]; var Changed=MapValue(Edit["parameters"]); double Value=NumberValue(Edit,"value");
        Check(Edit.Count==4 && TextValue(Edit,"parameter")==Control.Parameter && Changed.Count==1
            && NumberValue(Changed,Control.Parameter).Equals(Value) && Control.Allows(Value) && !Value.Equals(Current)
            && SameProgram(Program,Edit["program"],Control.Parameter,Edit["value"]),"Invalid recipe control edit");
    }

    static bool IsControlProgram(Dictionary<string,object> Program)
    {
        object Profile, Recipe;
        return Program.TryGetValue("profile",out Profile) && Profile!=null && MapValue(Profile).TryGetValue("recipe",out Recipe)
            && Recipe is string && RecipeControls.ContainsKey((string)Recipe);
    }

    void EditControl<T>(IModelDoc2 Document,IFeature Owner,string Field,Func<T,bool> Access,Action<T> Release,
        Action<T> Write,Func<T,object> Read,object Requested) where T:class
    {
        EditDefinition<T>(Document,Owner,"Edit "+Field,(Data,Doc,Component)=>Access(Data),Release,Write,
            Data=>new[]{Read(Data)},new[]{Requested});
    }

    void ControlEdit(IModelDoc2 Document,Dictionary<string,object> Program,string Parameter,double Value)
    {
        var Control=AddedControl(Program,Parameter)??RecipeControls[TextValue(MapValue(Program["profile"]),"recipe")];
        Check(Parameter==Control.Parameter && Control.Allows(Value),"Recipe control edit outside its domain");
        var Owner=Features(Document).Single(Feature=>Feature.Name==TextValue(MapValue(Program["operation"]),"feature_name"));
        var Model=NativeCast<ModelDoc2>(Document);
        double Metres=Value*.001; int Code=(int)Value;
        switch(Control.Field) {
            case "face_chamfer.distance":
            case "fillet.radius":
                EditDefinition<ISimpleFilletFeatureData2>(Document,Owner,"Edit "+Control.Field,
                    (Data,Doc,Component)=>Data.AccessSelections(Doc,Component),Data=>Data.ReleaseSelectionAccess(),
                    Data=>Data.DefaultRadius=Metres,Data=>new object[]{Data.DefaultRadius},new object[]{Metres},
                    editDriver:()=>EditDefinitionDimension(Document,new[]{Owner},"Edit "+Control.Field,
                        ()=>NativeCast<ISimpleFilletFeatureData2>(Owner.GetDefinition()).DefaultRadius,Metres));
                return;
            case "chamfer.distance1":
                EditControl<IChamferFeatureData2>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Document,null),
                    Data=>Data.ReleaseSelectionAccess(),Data=>Data.SetEdgeChamferDistance(0,Metres),Data=>Data.GetEdgeChamferDistance(0),Metres);
                return;
            case "vertex_chamfer.distance1":
                EditControl<IChamferFeatureData2>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Document,null),
                    Data=>Data.ReleaseSelectionAccess(),Data=>Data.SetVertexChamferDistance(0,Metres),Data=>Data.GetVertexChamferDistance(0),Metres);
                return;
            case "helix.height":
                EditControl<IHelixFeatureData>(Document,Owner,Control.Field,Data=>true,Data=>{},
                    Data=>Data.Height=Metres,Data=>Data.Height,Metres);
                return;
            case "helix.pitch":
            case "spiral.pitch":
                EditControl<IHelixFeatureData>(Document,Owner,Control.Field,Data=>true,Data=>{},
                    Data=>Data.Pitch=Metres,Data=>Data.Pitch,Metres);
                return;
            case "combine.operation":
                EditControl<ICombineBodiesFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Model,null),
                    Data=>Data.ReleaseSelectionAccess(),Data=>WriteCombine(Data,Code),Data=>Data.OperationType,Code);
                return;
            case "delete_body.keep":
                EditControl<IDeleteBodyFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Model,null),
                    Data=>Data.ReleaseSelectionAccess(),Data=>Data.KeepBodies=Code==1,Data=>Data.KeepBodies,Code==1);
                return;
            case "composite.first_source":
                EditControl<ICompositeCurveFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Model,null),
                    Data=>Data.ReleaseSelectionAccess(),
                    Data=>Data.SetEntitiesToJoin(CurveSourceEdges(Document).Skip(Code).Take(3).Select(Edge=>new DispatchWrapper(Edge)).ToArray()),
                    Data=>CompositeFirstSource(Document,Data),Code);
                return;
            case "point_curve.points":
                EditControl<IReferencePointCurveFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Model,null),
                    Data=>Data.ReleaseSelectionAccess(),
                    Data=>Data.SetThroughPoints(CurveSourcePoints(Document).Take(Code).Select(Point=>new DispatchWrapper(Point)).ToArray()),
                    Data=>Data.GetThroughPointCount(),Code);
                return;
            case "reference.choice":
                ReferenceChoiceEdit(Document,Owner,TextValue(MapValue(Program["profile"]),"recipe"),Code);
                return;
            case "mirror.merge":
                MirrorMergeEdit(Document,Owner,Code==1);
                return;
            case "extrude.merge":
                EditControl<IExtrudeFeatureData2>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Document,null),
                    Data=>Data.ReleaseSelectionAccess(),Data=>Data.Merge=Code==1,Data=>Data.Merge,Code==1);
                return;
            case "sweep.twist_deg":
                EditControl<ISweepFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Document,null),
                    Data=>Data.ReleaseSelectionAccess(),Data=>WriteSweepTwist(Data,Value*Math.PI/180),SweepTwist,Value*Math.PI/180);
                return;
            case "split.consume":
                EditControl<ISplitBodyFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Model,null),
                    Data=>Data.ReleaseSelectionAccess(),Data=>Data.Consume=Code==1,Data=>Data.Consume,Code==1);
                return;
            case "planar.boundary":
                EditControl<ISurfacePlanarFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Document,null),
                    Data=>Data.ReleaseSelectionAccess(),
                    Data=>Data.BoundingEntities=new[]{new DispatchWrapper(PlanarBoundaryChoices(Document)[Code])},
                    Data=>PlanarBoundaryChoice(Document,Data),Code);
                return;
            default:
                Check(Control.Field=="delete_face.option","Unknown recipe control "+Control.Field);
                // once a face fill fails, every later fill in the same process fails, so the retry needs a fresh one
                try {
                    EditControl<IDeleteFaceFeatureData>(Document,Owner,Control.Field,Data=>Data.AccessSelections(Document,null),
                        Data=>Data.ReleaseSelectionAccess(),Data=>Data.Options=Code,Data=>DeleteFaceOption(Data,Code!=0),Code);
                } catch(InvalidOperationException Error) {
                    if(Code==0) throw;
                    throw new InvalidOperationException("Face fill unavailable in this process: "+Error.Message,Error);
                }
                Check((Array(NativeCast<IPartDoc>(Document).GetBodies2(0,false)).Length==1)==(Code!=0),"Delete face edit left the other body kind");
                return;
        }
    }

    // writing the source list back repeats BodyA in it, so only a subtract names its main body and tool
    static void WriteCombine(ICombineBodiesFeatureData Data,int Code)
    {
        var Sources=Array(Data.BodiesToCombine).Cast<IBody2>().ToList();
        if(Data.MainBody!=null) Sources.Add(NativeCast<IBody2>(Data.MainBody));
        Check(Sources.Select(Body=>Body.Name).OrderBy(Name=>Name).SequenceEqual(new[]{"BodyA","BodyB"}),"Combine edit sources differ");
        Data.OperationType=Code;
        if(Code!=(int)swCombineBodiesOperationType_e.swCombineBodiesOperationSubtract) return;
        Data.MainBody=NativeCast<Body2>(Sources.Single(Body=>Body.Name=="BodyA"));
        Data.BodiesToCombine=new[]{new DispatchWrapper(Sources.Single(Body=>Body.Name=="BodyB"))};
    }

    // SOLIDWORKS keeps the first segment count of a composite curve for the session, so the edit moves the path instead of shortening it
    int CompositeFirstSource(IModelDoc2 Document,ICompositeCurveFeatureData Data)
    {
        object Types; var Sources=Array(Data.GetEntitiesToJoin(out Types));
        var Unused=CurveSourceEdges(Document).Select((Edge,Index)=>new{Index,Used=Sources.Any(Item=>app.IsSame(Item,Edge)==1)})
            .Where(Item=>!Item.Used).Select(Item=>Item.Index).ToArray();
        Check(Sources.Length==3 && Unused.Length==1,"Composite curve does not join three of the four top edges");
        return (Unused[0]+1)%4;
    }

    // SOLIDWORKS can report a fill as the default option, so a closed result separates the two
    static int DeleteFaceOption(IDeleteFaceFeatureData Data,bool Closed)
    {
        return Data.Options==(int)swFaceDeleteOption_e.swFaceDelete_Default && Closed?(int)swFaceDeleteOption_e.swFaceDelete_Fill:Data.Options;
    }

    static double ControlValue(object Definition,string Field)
    {
        switch(Field) {
            case "fillet.radius": return ((ISimpleFilletFeatureData2)Definition).DefaultRadius*1000;
            case "chamfer.distance1": return ((IChamferFeatureData2)Definition).GetEdgeChamferDistance(0)*1000;
            case "vertex_chamfer.distance1": return ((IChamferFeatureData2)Definition).GetVertexChamferDistance(0)*1000;
            case "helix.height": return ((IHelixFeatureData)Definition).Height*1000;
            case "helix.pitch":
            case "spiral.pitch": return ((IHelixFeatureData)Definition).Pitch*1000;
            case "combine.operation": return ((ICombineBodiesFeatureData)Definition).OperationType;
            case "delete_body.keep": return ((IDeleteBodyFeatureData)Definition).KeepBodies?1:0;
            case "mirror.merge": return ((IMirrorSolidFeatureData)Definition).Merge?1:0;
            case "extrude.merge": return ((IExtrudeFeatureData2)Definition).Merge?1:0;
            case "sweep.twist_deg": return (double)SweepTwist((ISweepFeatureData)Definition)*180/Math.PI;
            case "split.consume": return ((ISplitBodyFeatureData)Definition).Consume?1:0;
            case "point_curve.points": return ((IReferencePointCurveFeatureData)Definition).GetThroughPointCount();
            default: return double.NaN;
        }
    }
}
