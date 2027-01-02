from convert.adapters.solidworks.Container.Archive import KLayoutValue
from convert.adapters.solidworks.Config.Rules.RunRules import GuardRule


# ordinary scalar unit classes consume their own fixed record widths
def UnitLeaves() -> dict[str, KLayoutValue]:
    return {
        "moNumberUserUnits_c": {"runs": {"leaf": 62}},
        "moFloatNumberUserUnits_c": {"runs": {"leaf": 62}},
        "moSpringConstantUnits_c": {"runs": {"leaf": 62}},
        "moStressUnits_c": {"runs": {"leaf": 62}},
        "moGravityUnits_c": {"runs": {"leaf": 62}},
        "moLinearMotorUnits_c": {"runs": {"leaf": 62}},
        "moRotaryMotorUnits_c": {"runs": {"leaf": 62}},
        "moFrequencyUserUnits_c": {"runs": {"leaf": 62}},
        "moAngleUserUnits_c": {"runs": {"leaf": 64}},
        "moUnitSysUnits_c": {"runs": {"leaf": 64}},
        "moForceUnits_c": {"runs": {"leaf": 64}},
        "moPowerUnits_c": {"runs": {"leaf": 64}},
        "moEnergyUnits_c": {"runs": {"leaf": 64}},
        "moTimeUnits_c": {"runs": {"leaf": 64}},
    }


# the remaining root children retain their repeat counts and distinct fixed or guarded widths
def UnitRules() -> dict[str, KLayoutValue]:
    return {
        "moUnitsTable_c": {
            "child_slots": ["*", "..."],
            "runs": {"lead": 2, "0": 0},
            "repeat_count": {"run": "lead", "width": 2, "at": 0},
        },
        "moLengthUserUnits_c": {
            "child_slots": ["moLengthUserUnits_c"],
            "runs": {"lead": 64, "0": 0},
        },
        "moDensityUnits_c": {"variable_runs": [GuardRule("leaf", 73, 66, 1, 0)]},
        "moUnitComponent_c": {
            "child_slots": ["moPart_c"],
            "runs": {"lead": 0},
            "variable_runs": [GuardRule("0", 1, 0, 1, 0)],
        },
        "gcCurvatureObject_c": {"runs": {"leaf": 48}},
        "moTransRefPlaneData_c": {"runs": {"leaf": 24}},
    }
