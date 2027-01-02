from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField

# these edges name one sketch segment beside the shared identity record
KSingleEdges = (
    "moBottomEdgeIdRep_c",
    "moEndEdgeIdRep_c",
    "moSegmEdgeIdRep_c",
    "moSimpleEdgeIdRep_c",
    "moStartEdgeIdRep_c",
    "moTopEdgeIdRep_c",
)

# radiated edges keep both of the ordinals that place them on their source edge
KDoubleEdges = ("moRadiateEdgeIdRep_c", "moRadiateOrigEdgeIdRep_c")

# edges made by later features follow the same identity shapes as the faces do
KEdgeIdFields = MappingProxyType(
    {
        "moDerivedEdgeIdRep_c": (NativeField("Base", "moDerivedSurfIdRep_c"),),
        **dict.fromkeys(KSingleEdges, (NativeField("Base", "er.FUN_4bbaa6a0"),)),
        **dict.fromkeys(
            KDoubleEdges, (NativeField("Base", "er.FUN_4bba41f0.FUN_4bbabca0"),)
        ),
    }
)
