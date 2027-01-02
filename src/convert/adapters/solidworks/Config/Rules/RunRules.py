from convert.adapters.solidworks.Container.Archive import KLayoutValue


# variable strings preserve the measured leading and trailing fixed widths in each owner
def TextRule(
    SlotValue: str, AtValue: int, TailValue: int = 0
) -> dict[str, KLayoutValue]:
    return {
        "slot": SlotValue,
        "rule": "string",
        "at": AtValue,
        **({"tail": TailValue} if TailValue else {}),
    }


# version and state guards consume fields only when their measured condition holds
def GuardRule(
    SlotValue: str,
    AtValue: int,
    PredAt: int,
    PredWidth: int,
    Expected: int,
    TailValue: int = 0,
) -> dict[str, KLayoutValue]:
    return {
        "slot": SlotValue,
        "rule": "guard",
        "at": AtValue,
        "predicate_at": PredAt,
        "predicate_width": PredWidth,
        "values": [Expected],
        **({"tail": TailValue} if TailValue else {}),
    }
