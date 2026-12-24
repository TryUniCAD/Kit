from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Properties.ReadPropManager import (
    ReadPropManager,
)
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Properties.ReadConfigProps import ReadConfigEmpty
from convert.adapters.solidworks.Core.Properties.ReadSummarySave import ReadSummarySave
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# qualifying empty owners must retain the independently observed save and configuration provenance
def KeepEmptyProps(Document: CadDocument, Archive: SldprtArchive) -> CadDocument:
    Manager = Archive.get("Contents/CusProps")
    try:
        if (
            Manager is None
            or ContainerMo(Archive.streams) != 19000
            or ReadPropManager(Manager, 19000)
            not in ("empty_key_zero_file", "empty_key_zero_file_and_cut_list")
        ):
            return Document
    except (TypeError, ValueError, KeyError, SyntaxError):
        return Document
    Metadata = dict(Document.metadata)
    Summary = Archive.get("docProps/core.xml")
    if Summary is not None and (SavedValue := ReadSummarySave(Summary)) is not None:
        Metadata["solidworks.summary_save_provenance"] = SavedValue
    if (OwnerValue := ReadConfigEmpty(Document, Archive)) is not None:
        Metadata["solidworks.empty_configuration_property_owner"] = OwnerValue
    return ReplaceValue(Document, metadata=FreezeMapping(Metadata))
