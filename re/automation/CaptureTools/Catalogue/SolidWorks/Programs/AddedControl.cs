// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.Linq;

public sealed partial class SolidWorksCapture
{
    // recipes whose other parameters drive a supporting feature; the first choice is the value the recipe is built with
    static readonly Dictionary<string,double[]> AddedChoices=new Dictionary<string,double[]> {
        {"mirror-body",new[]{0.0,1}},
        {"extrude-up-to",new[]{1.0,0}},
        {"sweep-boss",new[]{0.0,90}},
        {"split-body",new[]{0.0,1}},
        {"surface-planar",new[]{0.0,1}},
    };

    static readonly Dictionary<string,RecipeControl> AddedControls=new Dictionary<string,RecipeControl> {
        {"mirror-body",new RecipeControl("merge_result","mirror.merge",AddedChoices["mirror-body"])},
        {"extrude-up-to",new RecipeControl("merge_result","extrude.merge",AddedChoices["extrude-up-to"])},
        {"sweep-boss",new RecipeControl("twist_deg","sweep.twist_deg",AddedChoices["sweep-boss"])},
        {"split-body",new RecipeControl("consume_bodies","split.consume",AddedChoices["split-body"])},
        {"surface-planar",new RecipeControl("boundary_choice","planar.boundary",AddedChoices["surface-planar"])},
    };

    static RecipeControl AddedControl(Dictionary<string,object> Program,string Parameter)
    {
        object Binding;
        if(!MapValue(Program["bindings"]).TryGetValue(Parameter,out Binding)) return null;
        return AddedControls.Values.SingleOrDefault(Control=>Control.Parameter==Parameter && Control.Field==TextValue(MapValue(Binding),"field"));
    }

    static bool HasAddedControl(Dictionary<string,object> Case)
    {
        object Recipe;
        return Case.TryGetValue("recipe",out Recipe) && Recipe is string && AddedControls.ContainsKey((string)Recipe);
    }

    static Dictionary<string,object> Without(object Value,string Name)
    {
        return MapValue(Value).Where(Item=>Item.Key!=Name).ToDictionary(Item=>Item.Key,Item=>Item.Value);
    }

    static Dictionary<string,object> With(Dictionary<string,object> Value,string Name,object Item)
    {
        return new Dictionary<string,object>(Value){{Name,Item}};
    }

    static Dictionary<string,object> WithoutProgramControl(Dictionary<string,object> Program,RecipeControl Control,double Built)
    {
        var Operation=MapValue(Program["operation"]); var Binding=MapValue(MapValue(Program["bindings"])[Control.Parameter]);
        Check(NumberValue(Operation,Control.Parameter).Equals(Built) && Binding.Count==2
            && TextValue(Binding,"owner")==TextValue(Operation,"feature_name") && TextValue(Binding,"field")==Control.Field,"Invalid added recipe control");
        return With(With(Without(Without(Program,"operation"),"bindings"),"operation",Without(Operation,Control.Parameter)),
            "bindings",Without(Program["bindings"],Control.Parameter));
    }

    // counts the numbers that move from the old to the new value, and returns -1 for any other difference
    static int ValueChanges(object Before,object After,double Old,double New)
    {
        var Fields=Before as Dictionary<string,object>; var Items=Before as System.Collections.IList;
        if(Fields!=null) {
            var Others=After as Dictionary<string,object>;
            if(Others==null || !Fields.Keys.OrderBy(Key=>Key).SequenceEqual(Others.Keys.OrderBy(Key=>Key))) return -1;
            var Counts=Fields.Select(Item=>ValueChanges(Item.Value,Others[Item.Key],Old,New)).ToArray(); return Counts.Contains(-1)?-1:Counts.Sum();
        }
        if(Items!=null) {
            var Others=After as System.Collections.IList; if(Others==null || Others.Count!=Items.Count) return -1;
            var Counts=Items.Cast<object>().Zip(Others.Cast<object>(),(Left,Right)=>ValueChanges(Left,Right,Old,New)).ToArray(); return Counts.Contains(-1)?-1:Counts.Sum();
        }
        if(Json.Serialize(Before)==Json.Serialize(After)) return 0;
        return Before is string || After is string || Before is bool || After is bool || Before==null || After==null
            || !Convert.ToDouble(Before).Equals(Old) || !Convert.ToDouble(After).Equals(New)?-1:1;
    }

    static void CheckOwnEdit(Dictionary<string,object> Program,Dictionary<string,object> Parameters,Dictionary<string,object> Edit)
    {
        string Name=TextValue(Edit,"parameter"); double Old=NumberValue(Parameters,Name), New=NumberValue(Edit,"value"); var Changed=MapValue(Edit["parameters"]);
        Check(Edit.Count==4 && !New.Equals(Old) && Changed.Count==Parameters.Count
            && Parameters.All(Item=>NumberValue(Changed,Item.Key).Equals(Item.Key==Name?New:NumberValue(Parameters,Item.Key)))
            && ValueChanges(Without(Without(Program,"edits"),"variants"),Edit["program"],Old,New)>0,"Recipe edit changes more than its own parameter");
    }

    // the added control and its edit are checked here, and the rest of the case then meets the contract it had before
    static Dictionary<string,object> WithoutAddedControl(Dictionary<string,object> Case)
    {
        string Recipe=TextValue(Case,"recipe"); var Control=AddedControls[Recipe]; string Name=Control.Parameter; double Built=AddedChoices[Recipe][0];
        var Parameters=MapValue(Case["parameters"]); var Options=MapValue(Case["options"]); var Program=MapValue(Options["program"]);
        Check(NumberValue(Parameters,Name).Equals(Built),"Added recipe control differs from its built value");
        var Edits=Array(Program["edits"]).Select(MapValue).ToArray();
        Check(Edits.Select(Item=>TextValue(Item,"parameter")).OrderBy(Key=>Key).SequenceEqual(Parameters.Keys.OrderBy(Key=>Key)),"Recipe edit roster differs");
        foreach(var Item in Edits) CheckOwnEdit(Program,Parameters,Item);
        var Edit=Edits.Single(Item=>TextValue(Item,"parameter")==Name); double Value=NumberValue(Edit,"value");
        Check(Control.Allows(Value) && SameProgram(Program,Edit["program"],Name,Edit["value"]),"Invalid added recipe control edit");
        foreach(var Variant in Array(Program["variants"]).Select(MapValue))
            Check(Json.Serialize(Variant["parameters"])==Json.Serialize(Parameters) && SameProgram(Program,Variant["program"]),"Recipe variant changes its program");
        Func<Dictionary<string,object>,Dictionary<string,object>> Strip=Row=> {
            Check(NumberValue(MapValue(Row["parameters"]),Name).Equals(Built),"Added recipe control moves with another change");
            return With(With(Without(Without(Row,"parameters"),"program"),"parameters",Without(Row["parameters"],Name)),
                "program",WithoutProgramControl(MapValue(Row["program"]),Control,Built));
        };
        var Kept=WithoutProgramControl(Program,Control,Built);
        Kept["edits"]=Edits.Where(Item=>Item!=Edit).Select(Strip).ToArray();
        var Remaining=new Dictionary<string,object>(Options);
        if(Recipe=="mirror-body" || Recipe=="extrude-up-to") {
            var Variants=Array(Program["variants"]).Select(MapValue).ToArray();
            Check(new[]{"baseline","units-inch"}.Contains(TextValue(Options,"variant"))
                && Variants.Select(Item=>TextValue(Item,"name")).Distinct().Count()==Variants.Length,"Invalid recipe variant roster");
            foreach(var Variant in Variants) {
                string Label=TextValue(Variant,"name"); var Expected=Without(Options,"program");
                Check(Label=="units-inch" || Recipe=="extrude-up-to" && (Label=="basis-yz" || Label=="basis-xz"),"Unknown recipe variant");
                if(Label=="units-inch") Expected["variant"]=Label; else Expected["basis"]=Label.Substring(6).ToUpperInvariant();
                Check(Variant.Count==4 && ValueChanges(Expected,Variant["options"],0,0)==0,"Recipe variant differs from its name");
            }
            Kept["variants"]=Array(Program["variants"]).Select(MapValue).Select(Strip).ToArray();
        } else {
            CheckUnitVariant(Case);
            Kept["variants"]=new object[0]; Remaining["variant"]="baseline";
        }
        Remaining["program"]=Kept;
        return With(With(Without(Without(Case,"parameters"),"options"),"parameters",Without(Parameters,Name)),"options",Remaining);
    }
}
