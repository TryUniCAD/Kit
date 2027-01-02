from dataclasses import dataclass as Dataclass

from interchange.assembly.TransformMatrix import TransformMatrix


# repeated local instances have a distinct placement and suppression context under each ancestor chain
@Dataclass(frozen=True, slots=True)
class WorldPlacement:
    InstancePath: tuple[str, ...]
    OwnerDefinitionId: str
    DefinitionId: str
    ConfigurationName: str
    ConfigurationId: str
    LocalValue: TransformMatrix
    WorldValue: TransformMatrix
    LocalSuppressed: bool
    PathSuppressed: bool
    LocalHidden: bool
    PathHidden: bool
