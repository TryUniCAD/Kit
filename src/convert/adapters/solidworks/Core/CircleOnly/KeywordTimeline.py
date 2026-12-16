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
def EmptyExplode(Step: FeatureStep) -> bool:
    Definition = Step.definition
    return (
        isinstance(Definition, NativeFeature)
        and Step.provenance is not None
        and Step.provenance.native_id == "19"
        and not Step.provenance.spans
        and not Step.suppressed
        and Step.operation is None
        and Step.sketch_id is None
        and not Step.input_feature_ids
        and not Step.parameter_ids
        and not Step.selection_ids
        and not Step.configuration_states
        and not Step.OutputBodyIds
        and Step.attributes.get("native_object_id") == 19
        and Step.attributes.get("native_properties")
        == {"id": "19", "Name": "", "Type": "Exploded Views"}
        and not Definition.object_data.get("native_class")
        and not Definition.object_data.get("record_data")
        and not Definition.object_data.get("dimensions")
        and Definition.object_data.get("operation") is None
    )


# a keyword-only entry stays available as source metadata after the timeline is projected
def ProjectKeywords(Document: CadDocument) -> CadDocument:
    Candidates = tuple(Step for Step in Document.feature_timeline if EmptyExplode(Step))
    if len(Candidates) != 1:
        return Document
    (Entry,) = Candidates
    if any(Entry.id in Step.input_feature_ids for Step in Document.feature_timeline):
        return Document
    if any(Body.final_feature_id == Entry.id for Body in Document.bodies):
        return Document
    return Replace(
        Document,
        feature_timeline=tuple(
            Step for Step in Document.feature_timeline if Step is not Entry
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
