from convert.adapters.solidworks.Archive.Construction.Sweeps.Refs.MakeSwContact import (
    MakeSwContact,
)
from convert.adapters.solidworks.Archive.Construction.Sweeps.SweepObjectRows import (
    MakeSweepRows,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# standard solid sweep starts with the actual section and path and no solved result state
def MakeSweepData(
    SectionValue: ArchiveNode, PathValue: ArchiveNode
) -> dict[str, object]:
    return {
        "f820_2c0": MakeSweepRows(SectionValue),
        "f820_2e0": MakeSweepRows(MakeSwContact(PathValue)),
        "f820_300": MakeSweepRows(),
        "f820_270": 0,
        "f820_274": 0,
        "f820_278": 0,
        "f820_70": 1.0,
        "f820_2ac": 0,
        "f820_2b0": 0,
        "f820_7c": 0,
        "f820_80": 0,
        "f820_98": MakeSweepRows(),
        "f820_e0": MakeSweepRows(),
        "f820_230": 0,
        "f820_78": 0,
        "f820_234": 0,
        "f820_238": 0.0,
        "f820_240": 0.0,
        "f820_248": 0,
        "f820_24c": 1,
        "f820_2b4": 0,
        "f820_280": 0.0,
        "f820_288": 0.0,
        "f820_290": 0,
        "f820_27c": 0,
        "f820_2a8": 0,
        "f820_258": 0,
        "f820_260": 0.0,
        "f820_298": None,
        "f820_2a0": None,
        "f820_2b8": 0,
        "f820_320": MakeSweepRows(),
        "f820_340": MakeSweepRows(),
        "f820_3b0": 0,
    }
