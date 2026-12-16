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
            StepValue
            for StepValue in Timeline
            if StepValue.name == SceneLabel.NameValue
            and StepValue.attributes.get("native_type") == SceneLabel.TypeValue
            and not StepValue.suppressed
        )
        for SceneLabel in Scene.Names
    )
    if any(len(RowValues) != 1 for RowValues in Matches):
        return ()
    Steps = tuple(RowValues[0] for RowValues in Matches)
    if len({StepValue.id for StepValue in Steps}) != len(Steps):
        return ()
    return Steps


# the source spans prove the identity and location of each scene row without qualifying its payload
def BindSceneSpan(
    StepValue: FeatureStep, SceneLabel: SceneName, Scene: CircleScene, Stream: str
) -> FeatureStep:
    Config = Stream.removesuffix("-ResolvedFeatures")
    Spans: tuple[ProvenanceSpan, ...] = (
        ProvenanceSpan(Config, SceneLabel.Offset, SceneLabel.Length, "scene-node-name"),
    )
    if SceneLabel.TypeValue == "Lights and Cameras":
        Spans += (
            ProvenanceSpan(
                Stream, Scene.AliasOffset, Scene.AliasLength, "scene-folder-alias"
            ),
        )
    Source = StepValue.provenance or Provenance("solidworks.sldprt")
    return Replace(StepValue, provenance=Replace(Source, spans=Spans))


# insert scene children at their verified resolved alias before the following folder owner
def ProjectScene(Document: CadDocument, Scene: CircleScene, Stream: str) -> CadDocument:
    Timeline = Document.feature_timeline
    RowValues = SceneRows(Timeline, Scene)
    Anchors = tuple(
        StepValue
        for StepValue in Timeline
        if StepValue.attributes.get("native_object_id") == Scene.NextFolderId
    )
    if not RowValues or len(Anchors) != 1:
        return Document
    WithoutScene = tuple(
        StepValue for StepValue in Timeline if StepValue not in RowValues
    )
    AnchorIndex = WithoutScene.index(Anchors[0])
    SceneSteps = tuple(
        BindSceneSpan(StepValue, SceneLabel, Scene, Stream)
        for StepValue, SceneLabel in zip(RowValues, Scene.Names, strict=True)
    )
    Ordered = WithoutScene[:AnchorIndex] + SceneSteps + WithoutScene[AnchorIndex:]
    return Replace(
        Document,
        feature_timeline=tuple(
            Replace(StepValue, order=Order) for Order, StepValue in enumerate(Ordered)
        ),
    )
