from hashlib import sha256 as CalcSha
from json import loads as LoadJson
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert.api.ApiOpen import OpenDocument
from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.LeaseMeasPath import LeaseMeasPath
from tests.Convert.Solidworks.PlainWriting.MakePartJson import MakePartJson


# both profile shapes must survive independent cli processes with only the editable model and its measurement
@MarkTests.parametrize("RoleName", ("Skew", "Step"))
def TestPartJson(TmpPath: FilePath, RoleName: str) -> None:
    Source, Receipt, Digest, NameValue = MakePartJson(TmpPath, RoleName)
    with LeaseMeasPath(TmpPath, NameValue) as Target:
        Outcome = CliProcess(
            TmpPath,
            "convert",
            str(Source),
            str(Target),
            "--native-measurement",
            str(Receipt),
            "--json",
        )
        assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
        Report = LoadJson(Outcome.stdout)
        assert Report["source_format"] == "interchange.json"
        assert Report["destination_format"] == "solidworks.sldprt"
        assert Report["application_usable"] is Report["vendor_loadable"] is True
        assert Report["dropped"] == []
        assert CalcSha(Target.read_bytes()).hexdigest() == Digest
        Document = OpenDocument(Target, StrictMode=True)
        assert Document.parameters[0].name == "D1"
        assert Document.brep is not None
        assert Document.sketches[0].closed_profile_entity_ids
