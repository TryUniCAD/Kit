from dataclasses import replace as ReplaceValue
from pathlib import Path as FilePath

from convert.api.ApiOpen import OpenDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.LeaseMeasPath import LeaseMeasPath
from tests.Convert.Solidworks.PlainWriting.MakePartJson import MakePartJson


# complete equality and independent output measurement must catch different failure modes before publication
def TestJsonGuard(TmpPath: FilePath) -> None:
    Source, Receipt, _, NameValue = MakePartJson(TmpPath, "Skew")
    Document = OpenDocument(Source)
    (Driver,) = Document.parameters
    (Feature,) = Document.feature_timeline
    assert type(Feature.definition) is ExtrudeFeature
    Length = ReplaceValue(Driver.value, value=21.5)
    Edited = ReplaceValue(
        Document,
        parameters=(ReplaceValue(Driver, value=Length),),
        feature_timeline=(
            ReplaceValue(
                Feature, definition=ReplaceValue(Feature.definition, length=Length)
            ),
        ),
    )
    Metadata = Document.metadata
    Cases = (
        (
            ReplaceValue(Document, metadata={**Metadata, "unmodeled": True}),
            "differs from its regenerated source",
        ),
        (
            ReplaceValue(
                Document, source=ReplaceValue(Document.source, sha256="0" * 64)
            ),
            "differs from its regenerated source",
        ),
        (
            ReplaceValue(
                Document, sketches=(ReplaceValue(Document.sketches[0], attributes={}),)
            ),
            "unqualified SOLIDWORKS sketch support",
        ),
        (
            ReplaceValue(
                Document,
                metadata={**Metadata, "kit.research_read_status": "unqualified"},
            ),
            "UnqualifiedResearch",
        ),
        (
            ReplaceValue(
                Document, metadata={**Metadata, "solidworks_source_bytes": b"retained"}
            ),
            "RetainedMetadata",
        ),
        (Edited, "no unique exact native measurement"),
    )
    with LeaseMeasPath(TmpPath, NameValue) as Target:
        _ = Target.write_bytes(b"untouched")
        for Changed, Message in Cases:
            _ = Source.write_text(Changed.to_json(), encoding="utf-8")
            Outcome = CliProcess(
                TmpPath,
                "convert",
                str(Source),
                str(Target),
                "--overwrite",
                "--native-measurement",
                str(Receipt),
                "--json",
            )
            assert Outcome.returncode == 1 and Message in Outcome.stderr, (
                Outcome.stdout + Outcome.stderr
            )
            assert Target.read_bytes() == b"untouched"
