from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleText import (
    ReadStyleText,
)
from convert.adapters.solidworks.Archive.Construction.Sweeps.SweepLabels import (
    SweepLabels,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.CheckSwDoc import CheckSwDoc
from convert.adapters.solidworks.Core.Preparation.Sweeps.ReadSwDrivers import (
    FindSwDrivers,
    ReadSwDensity,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.ReadSwProfiles import (
    ReadSwProfiles,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.ReadSwSketches import (
    ReadSwPath,
    ReadSwSection,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.SweepIntent import SweepIntent
from interchange.document.Models.DocumentModel import CadDocument


# project a complete ordinary neutral sweep through the actual typed section and path before any archive allocation
def PlanSweepPart(DocumentValue: CadDocument) -> SweepIntent:
    NameValue = ReadStyleText(
        DocumentValue.metadata.get("name"), "neutral sweep part name"
    )
    LabelsValue = SweepLabels(NameValue)
    CheckSwDoc(DocumentValue, LabelsValue)
    SectionValue, PathValue = ReadSwProfiles(DocumentValue, LabelsValue)
    SectionDrive, PathDrive, DensityDrive = FindSwDrivers(
        DocumentValue, SectionValue, PathValue
    )
    return SweepIntent(
        ReplaceValue(
            LabelsValue,
            SketchName=PathValue.name,
            FeatureName=DocumentValue.feature_timeline[0].name,
            SectionName=SectionValue.name,
        ),
        ReadSwSection(SectionValue, SectionDrive),
        ReadSwPath(PathValue, PathDrive),
        ReadSwDensity(DocumentValue, DensityDrive),
    )
