from dataclasses import replace as ReplaceValue
from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath

from convert.api.ApiOpen import OpenDocument
from interchange.Enums.EnumDocument import Capability
from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.LeaseMeasPath import LeaseMeasPath
from tests.Convert.Solidworks.PlainWriting.MakePartJson import MakePartJson


# canonical model comparison alone cannot expose lost aliases duplicate fields or filtered capabilities
def TestWireGuard(TmpPath: FilePath) -> None:
    Source, Receipt, _, NameValue = MakePartJson(TmpPath, "Skew")
    Document = OpenDocument(Source)
    Original = Source.read_text(encoding="utf-8")
    Record = LoadJson(Original)
    Record["feature_timeline"]["$tuple"][0]["definition"]["length"]["kind"] = "length"
    Unfiltered = ReplaceValue(
        Document, capabilities=Document.capabilities | {Capability.KNativePayloads}
    )
    Cases = (
        (
            '{"metadata":{"kit.research_read_status":"unqualified"},' + Original[1:],
            "Repeated SOLIDWORKS JSON field",
        ),
        (
            '{"Metadata":{"kit.research_read_status":"unqualified"},' + Original[1:],
            "lost or changed fields",
        ),
        (Unfiltered.to_json(), "lost or changed fields"),
        (DumpJson(Record), "differs from its regenerated source"),
    )
    with LeaseMeasPath(TmpPath, NameValue) as Target:
        _ = Target.write_bytes(b"untouched")
        for Changed, Message in Cases:
            _ = Source.write_text(Changed, encoding="utf-8")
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
