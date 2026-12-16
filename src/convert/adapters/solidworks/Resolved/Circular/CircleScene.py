# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from dataclasses import dataclass as Dataclass

from convert.adapters.solidworks.Container.Archive import ReadString, ReadTag
from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.ArchiveCursor import KArchiveEvent
from convert.adapters.solidworks.Resolved.SystemPrefix import SystemPrefix


# names bind the scene roster from configuration records to keyword identities
@Dataclass(frozen=True, slots=True)
class SceneName:
    NameValue: str
    TypeValue: str
    Offset: int
    Length: int


# the resolved environment alias places the configuration scene in the saved timeline
@Dataclass(frozen=True, slots=True)
class CircleScene:
    Names: tuple[SceneName, ...]
    NextFolderId: int
    AliasOffset: int
    AliasLength: int


# class names identify the scene row types exposed by the reader
KSceneTypes = {
    "moEnvFolder_c": "Lights and Cameras",
    "moAmbientLight_c": "Ambient",
    "moDirectionLight_c": "Directional",
}


# a scene name starts after its checked class and node name tokens
def DecodeSceneName(
    Config: bytes, EventValue: KArchiveEvent, NameEvent: KArchiveEvent
) -> SceneName:
    Offset, _, _, ClassName, _ = EventValue
    NameOffset = NameEvent[0]
    RequireArch(NameEvent[3], "moNodeName_c", "saved scene name pointer")
    TextOffset = NameOffset + ReadTag(Config, NameOffset).size
    NameValue, Width = ReadString(Config, TextOffset)
    RequireArch(bool(NameValue), True, "nonempty scene name")
    return SceneName(
        NameValue, KSceneTypes[ClassName or ""], Offset, TextOffset + Width - Offset
    )


# the name roster is valid only for the configuration owning the resolved environment alias
def ReadCircleScene(
    Config: bytes, Events: list[KArchiveEvent], System: SystemPrefix
) -> CircleScene:
    Records = tuple(
        (Entry, NextEvent)
        for Entry, NextEvent in zip(Events, Events[1:])
        if Entry[3] in KSceneTypes
    )
    RequireArch(
        tuple(Entry[3] for Entry, _ in Records),
        ("moEnvFolder_c", "moAmbientLight_c", *("moDirectionLight_c",) * 3),
        "ordinary circle scene roster",
    )
    RequireArch(Records[0][0][4], System.Environment, "resolved environment alias")
    Anchor = next(
        Folder for Folder in System.LaterFolders if Folder.Offset > System.EnvOffset
    )
    return CircleScene(
        tuple(
            DecodeSceneName(Config, Entry, SceneLabel) for Entry, SceneLabel in Records
        ),
        Anchor.FeatureId,
        System.EnvOffset,
        Anchor.Offset - System.EnvOffset,
    )
