# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from dataclasses import replace as Replace

from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.FeatureKinds import NativeFeature


# the unnamed keyword has archive metadata but no native feature or dependency
def IsEmptyExplode(StepValue: FeatureStep) -> bool:
    Definition = StepValue.definition
    return (
        isinstance(Definition, NativeFeature)
        and StepValue.provenance is not None
        and StepValue.provenance.native_id == "19"
        and not StepValue.provenance.spans
        and not StepValue.suppressed
        and StepValue.operation is None
        and StepValue.sketch_id is None
        and not StepValue.input_feature_ids
        and not StepValue.parameter_ids
        and not StepValue.selection_ids
        and not StepValue.configuration_states
        and not StepValue.OutputBodyIds
        and StepValue.attributes.get("native_object_id") == 19
        and StepValue.attributes.get("native_properties")
        == {"id": "19", "Name": "", "Type": "Exploded Views"}
        and not Definition.object_data.get("native_class")
        and not Definition.object_data.get("record_data")
        and not Definition.object_data.get("dimensions")
        and Definition.object_data.get("operation") is None
    )


# a keyword entry stays available as source metadata after the timeline is projected
def ProjectKeywords(Document: CadDocument) -> CadDocument:
    Candidates = tuple(
        StepValue
        for StepValue in Document.feature_timeline
        if IsEmptyExplode(StepValue)
    )
    if len(Candidates) != 1:
        return Document
    (Entry,) = Candidates
    if any(
        Entry.id in StepValue.input_feature_ids
        for StepValue in Document.feature_timeline
    ):
        return Document
    if any(BodyValue.final_feature_id == Entry.id for BodyValue in Document.bodies):
        return Document
    return Replace(
        Document,
        feature_timeline=tuple(
            StepValue
            for StepValue in Document.feature_timeline
            if StepValue is not Entry
        ),
        metadata=FreezeMapping(
            {
                **Document.metadata,
                "solidworks.keyword_only_exploded_views": Entry.attributes[
                    "native_properties"
                ],
            }
        ),
    )
