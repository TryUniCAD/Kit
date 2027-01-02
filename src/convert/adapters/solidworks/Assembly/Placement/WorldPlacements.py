from collections.abc import Mapping
from typing import cast as CastValue

from convert.adapters.solidworks.Assembly.Placement.PlacementWalk import PlacementWalk
from convert.adapters.solidworks.Assembly.Placement.WorldPlacement import WorldPlacement
from convert.adapters.solidworks.Container.Format import KAsmFormatId
from interchange.document.Models.DocumentModel import AssemblyData, CadDocument
from interchange.Enums.EnumUnits import UnitSystem


# the reader retains counts independently so missing records cannot silently shorten a partial import
def PlacementRows(Assembly: AssemblyData) -> tuple[object, ...]:
    Stored = Assembly.attributes
    Records = Stored.get("flattened_occurrences")
    if not isinstance(Records, tuple):
        raise ValueError("assembly placement requires expanded occurrence records")
    Entries = CastValue(tuple[object, ...], Records)
    for Field, Total in (
        ("flattened_occurrence_count", len(Entries)),
        ("native_definition_count", len(Assembly.definitions)),
        ("native_instance_count", len(Assembly.instances)),
    ):
        Count = Stored.get(Field)
        if type(Count) is not int or Count != Total:
            raise ValueError(f"assembly placement disagrees with {Field}")
    return Entries


# a local id alone cannot distinguish the same nested instance under two placements of its parent
def MatchPlacement(Entry: object, Position: WorldPlacement) -> WorldPlacement:
    if not isinstance(Entry, Mapping):
        raise ValueError("assembly placement requires an occurrence record")
    Record = CastValue(Mapping[str, object], Entry)
    Chain = Position.InstancePath
    Depth = Record.get("depth")
    if (
        type(Depth) is not int
        or Depth != len(Chain) - 1
        or Record.get("instance_path") != Chain
        or Record.get("occurrence_id") != Chain[-1]
        or Record.get("definition_id") != Position.DefinitionId
    ):
        raise ValueError("assembly placement disagrees with the expanded instance path")
    return Position


# only the decoded assembly owns both the native expansion order and the millimetre placement convention
def WorldPlacements(Document: CadDocument) -> tuple[WorldPlacement, ...]:
    Assembly = Document.assembly
    if (
        Assembly is None
        or Document.source.format_id != KAsmFormatId
        or Document.units != UnitSystem.KMillimeter
    ):
        raise ValueError("expected a decoded SOLIDWORKS assembly in millimetres")
    return tuple(
        MatchPlacement(Entry, Position)
        for Entry, Position in zip(
            PlacementRows(Assembly), PlacementWalk(Assembly), strict=True
        )
    )
