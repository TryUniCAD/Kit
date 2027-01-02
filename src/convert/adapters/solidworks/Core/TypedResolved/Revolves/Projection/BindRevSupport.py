from dataclasses import replace as ReplaceValue
from convert.adapters.solidworks.Core.Native import KRefSupportSource
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Projection.MakeRevSketch import (
    MakeRevSketch,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.RevolveOwner import (
    RevolveOwner,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.Sketch import Sketch


# the declared plane reference must override the provisional support inferred from stream order
def BindRevSupport(Document: CadDocument, Owner: RevolveOwner) -> tuple[Sketch, str]:
    (Profile,) = Document.sketches
    Reference = RequireNative(
        Owner.ProfileValue.FieldsValue.get("pd_f78"), "moCompRefPlane_c"
    )
    Identity = NativeRecord(Reference.FieldsValue.get("ff0")).get("f00")
    PlaneId = f"sldprt:plane:{Identity}"
    (Support,) = (Plane for Plane in Document.support_planes if Plane.id == PlaneId)
    if type(Identity) is not int or Support.transform != Owner.FrameValue.SupportValue:
        raise ValueError("revolution support disagrees with the linked principal plane")
    Typed = MakeRevSketch(Profile, Owner)
    Attributes = FreezeMapping(
        {
            **Typed.attributes,
            "support_plane_native_id": Identity,
            "support_plane_source": KRefSupportSource,
            "unframed_support_plane_native_id": None,
        }
    )
    return (
        ReplaceValue(Typed, support_plane_id=PlaneId, attributes=Attributes),
        f"sldprt:feature:{Identity}",
    )
