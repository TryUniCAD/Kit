from dataclasses import replace as ReplaceValue
from math import isclose as IsClose
from typing import Mapping as TypeMap

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
from convert.adapters.solidworks.Core.Partition.PartTopology import LinearPartBox
from convert.adapters.solidworks.Core.Thin.ReadThinBody import ReadThinBody
from convert.adapters.solidworks.Core.Thin.ThinGeometry import MakeThinBody
from convert.adapters.solidworks.Core.Thin.ThinSource import ThinSource
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckSavedPrism import (
    CheckSavedPrism,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Core.Common import FreezeMapping
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Thin.FeatureThinExt import ThinExtrude
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.Records.RecordParameter import Parameter
from interchange.Records.RecordProvenance import Provenance
from interchange.Records.RecordTopology import TopologyCounts


# source and generated faces must corroborate complete body ownership before public attribution
def BindThinBody(
    Archive: SldprtArchive,
    Source: ThinSource,
    StepValue: FeatureStep,
    Definition: ThinExtrude,
    Params: tuple[Parameter, ...],
    Sketch: Sketch,
    Frames: TypeMap[str, SupportPlane],
    Existing: DesignBody,
    IncludeBrep: bool,
) -> tuple[DesignBody, BrepModel | None]:
    Saved = ReadThinBody(Archive, Source)
    Expected, Volume, AreaValue, Bounds = MakeThinBody(
        StepValue,
        Definition,
        {Value.id: Value for Value in Params},
        {Sketch.id: Sketch},
        Frames,
        Existing.id,
    )
    CheckSavedPrism(Saved.GeometryValue, Expected)
    ActualBox = LinearPartBox(Saved.GeometryValue)
    if ActualBox is None:
        raise ValueError("thin actual source body has no exact linear bounds")
    ActualMass, ExpectedMass = ReadPartMass(
        Saved.GeometryValue, ActualBox
    ), ReadPartMass(Expected, Bounds)
    if (
        ActualMass is None
        or ExpectedMass is None
        or not IsClose(ActualMass.Volume, Volume, rel_tol=1e-9, abs_tol=1e-6)
        or any(
            not IsClose(FirstValue, Right, rel_tol=1e-9, abs_tol=1e-6)
            for FirstValue, Right in zip(
                ActualMass.Centroid, ExpectedMass.Centroid, strict=True
            )
        )
    ):
        raise ValueError(
            "thin source body moments contradict the current live controls"
        )
    Geometry = ReplaceValue(
        Saved.GeometryValue,
        bodies=tuple(
            ReplaceValue(Value, design_body_id=Existing.id)
            for Value in Saved.GeometryValue.bodies
        ),
    )
    if Geometry.validate(frozenset({Existing.id})):
        raise ValueError("thin body binding invalidates the complete source geometry")
    Summary = TopologyCounts(
        solid_count=1,
        shell_count=len(Geometry.shells),
        face_count=len(Geometry.faces),
        edge_count=len(Geometry.edges),
        vertex_count=len(Geometry.vertices),
        volume=Volume if IncludeBrep else None,
        surface_area=AreaValue if IncludeBrep else None,
        bounding_box=Bounds if IncludeBrep else None,
        valid=True if IncludeBrep else None,
    )
    BodyValue = ReplaceValue(
        Existing,
        final_feature_id=StepValue.id,
        topology=Summary,
        provenance=Provenance(
            KPartFormatId, f"partition:body:{Saved.KernelId}", spans=Saved.Spans
        ),
        attributes=FreezeMapping(
            {
                **Existing.attributes,
                "native_body_atom_id": Saved.AtomId,
                "native_kernel_body_id": Saved.KernelId,
                "typed_thin_source_body": True,
                "thin_body_metrics_status": (
                    "decoded" if IncludeBrep else "not_requested"
                ),
                **(
                    {"solidworks.body_centroid_mm": ExpectedMass.Centroid}
                    if IncludeBrep
                    else {}
                ),
            }
        ),
    )
    return BodyValue, Geometry if IncludeBrep else None
