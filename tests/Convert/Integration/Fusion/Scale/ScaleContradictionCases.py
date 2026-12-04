from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.EntityCodec.Model.ValueMap import ValueMap
from convert.Formats.Fusion.EntityCodec.Model.ValuePair import ValuePair
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef

# genuine baseline mutations exercise complete controls ownership live dependencies source geometry and auxiliary selection boundaries
KScaleFaults: tuple[tuple[int, str, KEntityValue], ...] = (
    (304, "uniformScaling", False),
    (304, "scaled", False),
    (304, "cacheScaleFactor", 2.1),
    (304, "startModelHS", 9),
    (304, "isSuppressed", True),
    (306, "rrOwnerFeature", LocalRef(264)),
    (306, "value", 3.0),
    (305, "expression", "scale_factor + 0"),
    (303, "expression", "2.1"),
    (303, "unit", "mm"),
    (303, "isUserDefined", False),
    (303, "isDirty", True),
    (302, "rOwnFeature", LocalRef(304)),
    (308, "rParentFeature", LocalRef(264)),
    (311, "refBodies", ValueSeries(())),
    (309, "predecessors", ValueMap((ValuePair(LocalRef(311), 0),))),
    (312, "bodies", ValueMap((ValuePair("wrong body", 0),))),
    (323, "statusType", 1),
    (315, "trackingType", 32),
    (318, "m_entityId", 42),
    (38, "originName", "X"),
    (37, "rParent", LocalRef(1)),
    (390, "m_entityId", 42),
    (389, "m_entityRecipe", LocalRef(318)),
    (381, "m_entityRecipe", LocalRef(214)),
    (387, "progenitor", LocalRef(389)),
    (383, "cachedEntityId", 999),
    (351, "owningRootEntityName", "X" * len("APIAttributeDocRoot")),
)
