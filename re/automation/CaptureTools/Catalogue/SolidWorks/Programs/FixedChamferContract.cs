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

public sealed partial class SolidWorksCapture
{
    static readonly Dictionary<string,string> FixedChamferPins=new Dictionary<string,string> {
        {"chamfer-distance-distance","f9954594b1331781940b35829f7d3ee59951aa2a92d0c6b3304b4bb7cf955c7f"},
        {"chamfer-vertex","1e2928e1ed2682b39b4aa11cb5bcd40fc22a525096f6cd111d9264267285e2db"},
        {"chamfer-offset-face","a2e9f55c8bf67850073cb515808177a60082b6cc6b7f038ec99614419bd4cbce"},
        {"chamfer-face-face","588a3dca0ee09101990f01ef0dabe30642ec646965a1af316722efb8db2e783c"},
        {"chamfer-distance-study-first","f1a8473ebee8bb1c82b04472c964043a7eea216b6002c93ce779f6d7dedf4e1c"},
        {"chamfer-distance-study-second","a315111164536f40bd925184cfa167485317e30d93f2056507b80ecf57b10d43"},
    };
    static bool IsFixedChamferProgram(Dictionary<string,object> Program)
    {
        object Value;
        return Program.TryGetValue("operation",out Value) && TextValue(MapValue(Value),"kind")=="fixed_chamfer";
    }
    static void CheckFixedChamferCase(Dictionary<string,object> Case)
    {
        var Program=MapValue(MapValue(Case["options"])["program"]); string Recipe=TextValue(Case,"recipe");
        Check(Program.Keys.OrderBy(Value=>Value).SequenceEqual(new[]{"bindings","edits","operation","profile","recipe_sha256","schema","seed","variants"}),"Invalid fixed chamfer program fields");
        string Pin; Check(FixedChamferPins.TryGetValue(Recipe,out Pin) && TextValue(Program,"recipe_sha256")==Pin,"Unbound fixed chamfer source");
        var Seed=MapValue(Program["seed"]); var Profile=MapValue(Program["profile"]); var Op=MapValue(Program["operation"]);
        bool Study=Recipe=="chamfer-distance-study-first" || Recipe=="chamfer-distance-study-second";
        Check(Program["schema"] is int && (int)Program["schema"]==1 && Seed.Count==2 && TextValue(Seed,"kind")=="block"
            && TextValue(Seed,"source_sha256")=="f08a4a1dea51c0b61ca84e11ff28d1d058eac440fcfaa4d9b27fb9dc25b546dd","Unbound block seed");
        Check(Profile.Count==2 && TextValue(Profile,"kind")=="block_seed" && TextValue(Profile,"recipe")==Recipe
            && Op.Count==(Study?6:5) && TextValue(Op,"kind")=="fixed_chamfer" && TextValue(Op,"method")==(Study?"distance-distance":Recipe.Substring(8))
            && TextValue(Op,"effect")=="removes" && TextValue(Op,"feature_name")=="RecipeFeature","Invalid fixed chamfer operation");
        if(Study) {
            var Pair=Array(Op["study_distances_mm"]);
            object CaptureOnlyMarker;
            Check(Op.TryGetValue("capture_only",out CaptureOnlyMarker) && CaptureOnlyMarker is bool && (bool)CaptureOnlyMarker && Pair.Length==2,"Invalid study marker");
            double A=Convert.ToDouble(Pair[0]), B=Convert.ToDouble(Pair[1]);
            Check((Recipe=="chamfer-distance-study-first" && A.Equals(4) && B.Equals(2)) || (Recipe=="chamfer-distance-study-second" && A.Equals(3) && B.Equals(1)),"Unapproved chamfer study pair");
        }
        CheckControlCase(Case);
    }
}
