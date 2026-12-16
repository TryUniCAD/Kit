# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from struct import error as StructError

from convert.adapters.solidworks.Config.OrdinaryMap import ReadOrdinaryMap
from convert.adapters.solidworks.Config.RootLayout import KConfigGen
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.CircleOnly.KeywordTimeline import ProjectKeywords
from convert.adapters.solidworks.Core.CircleOnly.SceneTimeline import ProjectScene
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Resolved.Circular.CircleScene import ReadCircleScene
from convert.adapters.solidworks.Resolved.ResolvedHead import OpenResolved
from convert.adapters.solidworks.Resolved.SystemPrefix import ReadSysPrefix
from interchange.document.Models.DocumentModel import CadDocument


# a single resolved boss owns the body atom that shifts the scene prefix past the sketch layout
def BindBossScene(
    Document: CadDocument, Model: NativeModel, Archive: SldprtArchive
) -> CadDocument:
    ConfigId = Model.active_configuration_id
    if ConfigId is None or len(Model.sketches) != 1 or len(Model.operations) != 1:
        return Document
    Parsed = Model.sketches[0].rectangle
    Owner = Model.operations[0]
    if (
        Parsed is None
        or Parsed.Boss is None
        or Parsed.Boss["native_feature_id"] != Owner.object_id
        or Owner.kind != "join"
        or Owner.profile_id != Parsed.Profile.FeatureId
        or ContainerMo(Archive.streams) != KConfigGen
    ):
        return Document
    Config = f"Contents/Config-{ConfigId}"
    Stream = f"{Config}-ResolvedFeatures"
    if Owner.native_stream != Stream:
        return Document
    try:
        ConfigData = Archive.require(Config)
        Mapping, MapWalk = ReadOrdinaryMap(ConfigData, KConfigGen)
        if MapWalk["atom_count"] != 1:
            return Document
        Prefix = ReadSysPrefix(OpenResolved(Archive.require(Stream), Mapping, 19))
        Scene = ReadCircleScene(ConfigData, MapWalk["pointers"], Prefix)
        Projected = ProjectScene(Document, Scene, Stream)
        if Projected is Document:
            return Document
        Result = ProjectKeywords(Projected)
        Result.assert_valid()
        return Result
    except (KeyError, IndexError, ValueError, StructError, StopIteration):
        return Document
