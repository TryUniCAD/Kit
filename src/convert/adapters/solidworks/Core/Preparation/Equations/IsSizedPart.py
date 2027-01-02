from interchange.document.Models.DocumentModel import CadDocument


# an expression or a pair of sketch sizes selects the anchored rectangle planner
def IsSizedPart(DocumentValue: CadDocument) -> bool:
    return any(
        ParamValue.expression is not None for ParamValue in DocumentValue.parameters
    ) or any(
        len(SketchValue.parameter_ids) == 2 for SketchValue in DocumentValue.sketches
    )
