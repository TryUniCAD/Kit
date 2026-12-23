from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TagAttrib import TagAttrib
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.AttribLinks import AttribLinks
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag


# a selected naming tag must belong to its complete reciprocal attribute chain rather than a coincidentally matching live record
def HoleOwnerTags(Table: LiveTable, Owner: int) -> FeatureTag:
    Entity = Table.Entities[Owner]
    if not isinstance(Entity, (BodyNode, FaceNode)):
        raise ValueError("Hole naming owner is not a source body or face")
    Current = Entity.Prefix.Attribute
    Prior = -1
    Visited: set[int] = set()
    FaceTags: list[FeatureTag] = []
    while Current != -1:
        Current = StableRef(Table, Current)
        if Current in Visited:
            raise ValueError("Hole selected attribute chain is cyclic")
        Visited.add(Current)
        NodeValue = Table.Entities[Current]
        Links = getattr(NodeValue, "Links", None)
        if not isinstance(Links, AttribLinks):
            raise ValueError("Hole selected attribute chain has an untyped link")
        if (
            StableRef(Table, Links.OwnerRef) != Owner
            or (-1 if Links.PriorAttrib == -1 else StableRef(Table, Links.PriorAttrib))
            != Prior
        ):
            raise ValueError(
                "Hole selected attribute chain ownership is not reciprocal"
            )
        if isinstance(NodeValue, TagAttrib):
            if NodeValue.Attribute != -1:
                raise ValueError(
                    "Hole nested generic naming attributes are unsupported"
                )
            FaceTags.extend(NodeValue.Groups)
        Prior, Current = Current, Links.NextAttrib
    if len(FaceTags) != 1:
        raise ValueError("Hole selected owner requires exactly one naming tag")
    return FaceTags[0]
