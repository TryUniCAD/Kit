from types import MappingProxyType

from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Curves.HelixFields import (
    KHelixFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Curves.CurveSchemas import (
    KCurveSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Curves.CurveVirtuals import (
    KCurveVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Datums.DatumRefFields import (
    KDatumRefFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Datums.DatumSchemas import (
    KDatumSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Datums.DatumVirtuals import (
    KDatumVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.HoleSchemas import (
    KHoleSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.HoleVirtuals import (
    KHoleVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedArcLength import (
    KSavedArcLength,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedCurveFields import (
    KSavedCurveFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedDatumFields import (
    KSavedDatumFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedExtrudeFields import (
    KSavedExtrudeFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedFaceFields import (
    KSavedFaceFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedHoleFields import (
    KSavedHoleFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedPatternFields import (
    KSavedPatternFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedSlotFields import (
    KSavedSlotFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SharedLayouts import (
    KSharedLayouts,
    KSharedSchemas,
    KSharedVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Shapes.ShapeFields import (
    KShapeFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Shapes.ShapeSchemas import (
    KShapeSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Shapes.ShapeVirtuals import (
    KShapeVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Sketches.SavedShapeFields import (
    KSavedShapeFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Sketches.SavedSizeFields import (
    KSavedSizeFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SketchSchemas import (
    KSketchSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SketchVirtuals import (
    KSketchVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SolidSchemas import (
    KSolidSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SolidVirtuals import (
    KSolidVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.BodyCopyFields import (
    KBodyCopyFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.EdgeIds import (
    KEdgeIdFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.FaceFields import (
    KFaceFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.FilletFields import (
    KFilletFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.PlaneFields import (
    KPlaneFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.SheetFields import (
    KSheetFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.SplitFields import (
    KSplitFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.StartFields import (
    KStartFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.SurfaceIds import (
    KSurfaceIdFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.ToolFields import (
    KToolFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.ToolSchemas import (
    KToolSchemas,
    KToolVirtuals,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Threads.SavedThreadFields import (
    KSavedThreadFields,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Threads.ThreadSchemas import (
    KThreadSchemas,
)
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Threads.ThreadVirtuals import (
    KThreadVirtuals,
)

# cached notes and historical marks retain a distinct saved owner
KSavedAuxTypes = MappingProxyType(
    {"moFtrFolder_c": (1,), "moNotesAreaFtrFolder_c": (1,), "moPMarkRecord_c": (1,)}
)

# saved archives admit the linked records required for their feature graph
KSavedLayouts = MappingProxyType(
    {
        **KSharedLayouts,
        **KSavedFaceFields,
        **KSavedHoleFields,
        **KDatumRefFields,
        **KSavedDatumFields,
        **KSavedCurveFields,
        **KHelixFields,
        **KSavedExtrudeFields,
        **KShapeFields,
        **KSavedArcLength,
        **KSavedPatternFields,
        **KSavedSlotFields,
        **KSavedThreadFields,
        **KSavedShapeFields,
        **KSavedSizeFields,
        **KStartFields,
        **KToolFields,
        **KFaceFields,
        **KBodyCopyFields,
        **KPlaneFields,
        **KSheetFields,
        **KSurfaceIdFields,
        **KEdgeIdFields,
        **KFilletFields,
        **KSplitFields,
    }
)

# feature classes join the shared schemas only on the saved source path
KSavedSchemas = MappingProxyType(
    {
        **KSharedSchemas,
        **KHoleSchemas,
        **KDatumSchemas,
        **KCurveSchemas,
        **KSolidSchemas,
        **KShapeSchemas,
        **KThreadSchemas,
        **KSketchSchemas,
        **KToolSchemas,
    }
)

# saved feature dispatch extends the shared slots without changing cold owners
KSavedVirtuals = MappingProxyType(
    {
        **KSharedVirtuals,
        **KHoleVirtuals,
        **KDatumVirtuals,
        **KCurveVirtuals,
        **KSolidVirtuals,
        **KShapeVirtuals,
        **KThreadVirtuals,
        **KSketchVirtuals,
        **KToolVirtuals,
    }
)
