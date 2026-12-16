# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from dataclasses import replace as Replace

from convert.adapters.solidworks.Resolved.Circular.CircleScene import (
    CircleScene,
    SceneName,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordProvenance import Provenance, ProvenanceSpan


# retain the compatibility view when source names or the resolved anchor cannot bind uniquely
def SceneRows(
    Timeline: tuple[FeatureStep, ...], Scene: CircleScene
) -> tuple[FeatureStep, ...]:
    Matches = tuple(
        tuple(
            Step
            for Step in Timeline
            if Step.name == Name.NameValue
            and Step.attributes.get("native_type") == Name.TypeValue
            and not Step.suppressed
        )
        for Name in Scene.Names
    )
    if any(len(Rows) != 1 for Rows in Matches):
        return ()
    return tuple(Rows[0] for Rows in Matches)


# the source spans prove the identity and location of each scene row without qualifying its payload
def BindSceneSpan(
    Step: FeatureStep, Name: SceneName, Scene: CircleScene, Stream: str
) -> FeatureStep:
    Config = Stream.removesuffix("-ResolvedFeatures")
    Spans = (ProvenanceSpan(Config, Name.Offset, Name.Length, "scene-node-name"),)
    if Name.TypeValue == "Lights and Cameras":
        Spans += (
            ProvenanceSpan(
                Stream, Scene.AliasOffset, Scene.AliasLength, "scene-folder-alias"
            ),
        )
    Source = Step.provenance or Provenance("solidworks.sldprt")
    return Replace(Step, provenance=Replace(Source, spans=Spans))


# insert scene children at their verified resolved alias before the following folder owner
def ProjectScene(Document: CadDocument, Scene: CircleScene, Stream: str) -> CadDocument:
    Timeline = Document.feature_timeline
    Rows = SceneRows(Timeline, Scene)
    Anchors = tuple(
        Step
        for Step in Timeline
        if Step.attributes.get("native_object_id") == Scene.NextFolderId
    )
    if not Rows or len(Anchors) != 1:
        return Document
    WithoutScene = tuple(Step for Step in Timeline if Step not in Rows)
    AnchorIndex = WithoutScene.index(Anchors[0])
    SceneSteps = tuple(
        BindSceneSpan(Step, Name, Scene, Stream)
        for Step, Name in zip(Rows, Scene.Names, strict=True)
    )
    Ordered = WithoutScene[:AnchorIndex] + SceneSteps + WithoutScene[AnchorIndex:]
    return Replace(
        Document,
        feature_timeline=tuple(
            Replace(Step, order=Order) for Order, Step in enumerate(Ordered)
        ),
    )
