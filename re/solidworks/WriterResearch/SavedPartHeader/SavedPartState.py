"""Connect typed saved headers to the existing codecs for native saved part owners."""

from dataclasses import dataclass

from SavedPartHeader import CONFIG_HEADER, HEADER_ROOT, SavedHeaderInput, capture_header_input, generate_saved_headers
from SavedLineResolved import generate_saved_resolved
from SavedPartInformation import KInfoXml, SavedInformation, capture_saved_information, emit_saved_information
from SavedPartSidecars import SavedSidecars, capture_saved_sidecars, emit_saved_sidecars
from SavedPartIndices import SavedIndices, capture_saved_indices, emit_saved_indices
from SavedPartMetadata import SavedMetadata, capture_saved_metadata, emit_saved_metadata
from convert.adapters.solidworks.Archive.Config.ConfigGraph import ConfigGraph
from convert.adapters.solidworks.Archive.Definition.ModelDefGraph import ModelDefGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Cmgr.WriteCmgrMut import WriteCmgrMut
from convert.adapters.solidworks.Archive.CmgrHeader.ReadMgrHeader import ReadMgrHeader
from convert.adapters.solidworks.Archive.CmgrHeader.WriteMgrHeader import WriteMgrHeader
from convert.adapters.solidworks.Archive.Config.WriteConfigMut import WriteConfigMut
from convert.adapters.solidworks.Archive.Definition.ReadModelDef import ReadModelDef
from convert.adapters.solidworks.Archive.Definition.WriteModelDef import WriteModelDef
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.History.ReadHistGraph import ReadHistGraph
from convert.adapters.solidworks.Archive.History.WriteHistGraph import WriteHistGraph

MANAGER = "Contents/CMgr"
MANAGER_DIRECTORY = "Contents/CMgrHdr2"
DEFINITION = "Contents/Definition"
HISTORY = "_MO_VERSION_19000/History"
BIOGRAPHY = "_MO_VERSION_19000/Biography"


@dataclass(frozen=True)
class SavedPartState:
    headers: SavedHeaderInput
    link: NativeLink
    manager: ArchiveNode
    directory: ArchiveNode
    definition: ModelDefGraph
    history: ArchiveNode
    biography: ArchiveNode
    metadata: SavedMetadata
    indices: SavedIndices
    sidecars: SavedSidecars
    information: SavedInformation


@dataclass(frozen=True)
class EmittedSavedMembers:
    streams: dict[str, bytes]
    configuration: ConfigGraph


def capture_saved_part_state(archive, link):
    version = KHeaderVersion
    config = link.ConfigValue
    resolved = link.ResolvedValue
    for report in (config.ReportValue, resolved.ReportValue):
        if not report["completed"] or report["missing_schemas"] or report["provisional_schemas"]:
            raise ValueError("the saved part recipe needs a fully typed linked feature graph")
    manager = ReadCmgrMut(archive.require(MANAGER), version)
    if manager.RootValue.FieldsValue["f658"] != 1 or resolved.ContextValue.get("cmgr_f658") != 1:
        raise ValueError("the saved part recipe requires the actual saved manager context")
    metadata = capture_saved_metadata(archive, config.HeaderValue)
    indices = capture_saved_indices(archive, link)
    return SavedPartState(
        capture_header_input(archive, link), link, manager.RootValue,
        ReadMgrHeader(archive.require(MANAGER_DIRECTORY), version).RootValue,
        ReadModelDef(archive.require(DEFINITION), version).GraphValue,
        ReadHistGraph(archive.require(HISTORY), version).RootValue,
        ReadHistGraph(archive.require(BIOGRAPHY), version).RootValue,
        metadata, indices, capture_saved_sidecars(archive, link, indices),
        capture_saved_information(archive, indices, metadata),
    )


def emit_saved_part_members(state):
    """Emit the scoped members and return the populated configuration allocation for ResolvedFeatures."""
    version = KHeaderVersion
    headers = generate_saved_headers(state.headers)
    config, allocation = WriteConfigMut(state.link.ConfigValue.RootValue, version, headers.configuration_owner)
    resolved, _ = generate_saved_resolved(state.link, allocation)
    members = emit_saved_metadata(state.metadata)
    members.update(emit_saved_indices(state.indices))
    members.update(emit_saved_sidecars(state.sidecars))
    members[KInfoXml] = emit_saved_information(state.information)
    members.update({
        HEADER_ROOT: headers.top,
        CONFIG_HEADER: headers.configuration,
        state.link.ConfigName: config,
        state.link.StreamName: resolved,
        MANAGER: WriteCmgrMut(state.manager, version),
        MANAGER_DIRECTORY: WriteMgrHeader(state.directory, version)[0],
        DEFINITION: WriteModelDef(state.definition).OutputValue,
        HISTORY: WriteHistGraph(state.history, version)[0],
        BIOGRAPHY: WriteHistGraph(state.biography, version)[0],
    })
    return EmittedSavedMembers(members, allocation)
