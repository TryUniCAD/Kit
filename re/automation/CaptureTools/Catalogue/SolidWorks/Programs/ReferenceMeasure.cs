// SPDX-License-Identifier: MIT
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    Dictionary<string,object> ReferenceProgramRead(IModelDoc2 Document,string Label,Dictionary<string,object> Program)
    {
        string Recipe=TextValue(MapValue(Program["profile"]),"recipe");
        var Reading=MeasureReference(Document,Recipe,Label);
        if(ControlCount(Recipe)==1) {
            var Control=RecipeControls[Recipe]; var Owner=Features(Document).Single(Feature=>Feature.Name=="RecipeFeature");
            Reading["parameter_bindings"]=Array(Reading["parameter_bindings"]).Concat(new object[]{
                Row("name",Control.Parameter,"owner",Owner.Name,"field",Control.Field,"value",ReferenceChoice(Owner,Recipe))}).ToArray();
        }
        if(Label=="as built") Reading["authoring_api_calls"]=referenceCalls;
        return Reading;
    }
}
