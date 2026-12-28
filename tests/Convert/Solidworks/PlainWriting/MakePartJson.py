from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath

from convert.api.ApiOpen import OpenDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource


# deleting the original before reconstruction exposes any hidden dependency on a captured source
def MakePartJson(
    Folder: FilePath, RoleName: str
) -> tuple[FilePath, FilePath, str, str]:
    Source, Envelope, Digest, NameValue = MakeColdSource(Folder, RoleName)
    Receipt = Folder / "Measurement.json"
    Target = Folder / "Model.json"
    _ = Receipt.write_text(DumpJson(Envelope), encoding="utf-8")
    Outcome = CliProcess(
        Folder,
        "convert",
        str(Source),
        str(Target),
        "--native-measurement",
        str(Receipt),
        "--json",
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Report = LoadJson(Outcome.stdout)
    assert Report["source_format"] == "solidworks.sldprt"
    assert Report["destination_format"] == "interchange.json"
    assert Report["dropped"] == []
    Source.unlink()
    TextValue = Target.read_text(encoding="utf-8")
    assert all(
        KeyValue not in TextValue
        for KeyValue in (
            "solidworks_source_bytes",
            "native_point_rows",
            "NativeFeature",
            "$bytes",
        )
    )
    Document = OpenDocument(Target, StrictMode=True)
    assert Document.source.sha256 == Digest
    assert Document.brep is None and not Document.brep_payloads
    (Driver,) = Document.parameters
    (Feature,) = Document.feature_timeline
    (Sketch,) = Document.sketches
    assert type(Feature.definition) is ExtrudeFeature
    assert Driver.value == Feature.definition.length and Driver.name == "D1"
    assert Driver.owner_id == Feature.id == Document.bodies[0].final_feature_id
    assert Feature.sketch_id == Sketch.id
    assert Sketch.support_plane_id == Document.support_planes[0].id
    assert Sketch.attributes == {"support_plane_source": "plane-reference"}
    assert len(Sketch.entities) == (3 if RoleName == "Skew" else 6)
    return Target, Receipt, Digest, NameValue
