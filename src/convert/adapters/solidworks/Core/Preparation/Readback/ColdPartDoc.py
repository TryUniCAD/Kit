from dataclasses import replace as ReplaceValue

from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.Sketch import Sketch
from interchange.Features.FeatureBody import DesignBody
from interchange.Records.RecordParameter import Parameter
from interchange.Records.RecordTopology import TopologyCounts


# every restored part drops only state that complete regeneration must reproduce
def ColdPartDoc(
    Document: CadDocument,
    NameValue: str,
    Parameters: tuple[Parameter, ...],
    Sketches: tuple[Sketch, ...],
    Features: tuple[FeatureStep, ...],
    Bodies: tuple[DesignBody, ...],
    Picks: tuple[Selection, ...] = (),
) -> CadDocument:
    Supports = {Profile.support_plane_id for Profile in Sketches}
    Planes = tuple(
        ReplaceValue(Plane, attributes=FreezeMapping(), provenance=None)
        for Plane in Document.support_planes
        if Plane.id in Supports
    )
    if len(Planes) != len(Supports):
        raise ValueError("SOLIDWORKS cold readback lacks an exact datum owner")
    return ReplaceValue(
        Document,
        source=ReplaceValue(Document.source, attributes=FreezeMapping()),
        configurations=(
            ReplaceValue(Document.configurations[0], attributes=FreezeMapping()),
        ),
        parameters=Parameters,
        support_planes=Planes,
        sketches=Sketches,
        selections=Picks,
        feature_timeline=Features,
        bodies=tuple(
            ReplaceValue(
                BodyValue,
                topology=TopologyCounts(),
                attributes=FreezeMapping(),
                provenance=None,
            )
            for BodyValue in Bodies
        ),
        brep=None,
        diagnostics=(),
        metadata=FreezeMapping({"name": NameValue}),
        capabilities=frozenset(),
    )
