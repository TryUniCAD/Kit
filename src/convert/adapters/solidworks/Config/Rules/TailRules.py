from convert.adapters.solidworks.Container.Archive import KLayoutValue
from convert.adapters.solidworks.Config.Rules.RunRules import GuardRule, TextRule


# the independent material continuation only exposes its own registered children
def MaterialRules() -> dict[str, KLayoutValue]:
    return {
        "gcXhatch_c": {"variable_runs": [TextRule("leaf", 0, 40)]},
        "moMaterial_c": {
            "child_slots": ["moDensityParameter_c"],
            "runs": {"lead": 0, "0": 0},
        },
        "moDensityParameter_c": {
            "child_slots": ["moNodeName_c", "moNodeName_c"],
            "runs": {"lead": 0},
            "variable_runs": [TextRule("0", 16), GuardRule("1", 9, 8, 1, 0)],
        },
        "uoModelData_c": {"child_slots": ["uoScene"], "runs": {"lead": 0, "0": 4}},
    }


# the later atom scope can resolve the name and visual owners without reopening the layout resource
def AtomRules() -> dict[str, KLayoutValue]:
    return {
        "moAtom_c": {
            "child_slots": ["moNodeName_c", "moVisualProperties_c"],
            "runs": {"lead": 0, "1": 58},
            "variable_runs": [TextRule("0", 16, 4)],
        },
    }
