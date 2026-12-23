from types import MappingProxyType

from convert.adapters.solidworks.Archive.Config.Master.MasterFieldRules import (
    KMasterFields,
)

# the direct sheet metal master has its own type and empty body list in this profile
KPartFeatureRules = MappingProxyType({"moSheetMetalMaster_c": KMasterFields})
