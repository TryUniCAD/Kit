# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256 as ShaDigest
from pathlib import Path as FilePath

from convert import open_document as OpenDocument
from interchange import FeatureKind, NativeFeatureDefinition


# the reopened wall carries the hyphenated keyword and an independently named binary class
def TestThinRevolve() -> None:
    Source = (
        FilePath(__file__).resolve().parents[4]
        / "re/solidworks/CatalogueEvidence/Revolve/ThinWall.SLDPRT"
    )
    assert (
        ShaDigest(Source.read_bytes()).hexdigest()
        == "03005c4905a060819d02562fab983626a026d63e246af5036e6f350eaaa3365f"
    )
    for WithBrep in (True, False):
        Document = OpenDocument(Source, strict=True, include_brep=WithBrep)
        (Revolve,) = tuple(
            Entry
            for Entry in Document.feature_timeline
            if Entry.name == "RecipeFeature"
        )
        assert Revolve.kind == FeatureKind.REVOLUTION
        assert Revolve.attributes["native_type"] == "Revolve-Thin"
        assert isinstance(Revolve.definition, NativeFeatureDefinition)
        assert Revolve.definition.object_data["native_class"] == "moRevolutionThin_c"
        assert Revolve.definition.object_data["record_data"]
        assert Revolve.operation is None
