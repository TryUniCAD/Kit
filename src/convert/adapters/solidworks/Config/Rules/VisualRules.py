from convert.adapters.solidworks.Container.Archive import KLayoutValue
from convert.adapters.solidworks.Config.Rules.RunRules import GuardRule, TextRule


# appearance spans occur in this order before unit children can be resolved
def VisualRules() -> list[KLayoutValue]:
    return [
        TextRule("leaf", 12),
        TextRule("leaf", 0),
        GuardRule("leaf", 52, 48, 4, 0),
        TextRule("leaf", 20),
        GuardRule("leaf", 8, 4, 4, 1),
        TextRule("leaf", 8),
        TextRule("leaf", 81),
        TextRule("leaf", 12),
        TextRule("leaf", 76),
        TextRule("leaf", 4),
        GuardRule("leaf", 4, 0, 4, 0),
        GuardRule("leaf", 4, 0, 4, 0),
        TextRule("leaf", 0),
        TextRule("leaf", 8),
        GuardRule("leaf", 24, 20, 4, 1),
        TextRule("leaf", 192),
        TextRule("leaf", 0),
        TextRule("leaf", 0),
        TextRule("leaf", 0),
        TextRule("leaf", 0),
        TextRule("leaf", 4),
        TextRule("leaf", 0),
        TextRule("leaf", 28),
        TextRule("leaf", 0),
        TextRule("leaf", 8),
        TextRule("leaf", 0),
        TextRule("leaf", 0),
    ]


# names and presentation are distinct class entries in the same root scope
def VisualOwners() -> dict[str, KLayoutValue]:
    return {
        "moNodeName_c": {"variable_runs": [TextRule("leaf", 0)]},
        "moVisualProperties_c": {"variable_runs": VisualRules()},
    }
