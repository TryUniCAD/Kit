from convert.adapters.solidworks.Container.Archive import KLayoutValue
from convert.adapters.solidworks.Config.Rules.RunRules import GuardRule, TextRule
from convert.adapters.solidworks.Config.Rules.VisualRules import VisualOwners
from convert.adapters.solidworks.Config.Rules.UnitRules import UnitLeaves, UnitRules


# the part root must bind its first six children before walking later scopes
def RootClasses() -> dict[str, KLayoutValue]:
    return {
        "moPart_c": {
            "child_slots": [
                "moNodeName_c",
                "moVisualProperties_c",
                "moUnitsTable_c",
                "moUnitComponent_c",
                "gcCurvatureObject_c",
                "moTransRefPlaneData_c",
            ],
            "runs": {"1": 0, "2": 0, "4": 0},
            "variable_runs": [
                GuardRule("lead", 0, 8, 4, 19000, 12),
                GuardRule("0", 0, 4, 4, 1073741824),
                TextRule("0", 16, 4),
                GuardRule("3", 4, 0, 4, 0),
                GuardRule("3", 4, 0, 4, 0),
                GuardRule("3", 1, 0, 1, 0),
            ],
        },
    }


# early ownership excludes the material and atom classes until their stream slots are reached
def PrefixRules() -> dict[str, KLayoutValue]:
    return RootClasses() | VisualOwners() | UnitLeaves() | UnitRules()
