from dataclasses import replace as ReplaceData
from pathlib import Path as FilePath

from tests.Convert.Integration.Fusion.SpanAuthoring.MakeSpanModel import MakeSpanModel
from tests.Convert.Integration.Fusion.SpanAuthoring.RunPrepCli import RunPrepCli


# malformed neutral state must fail before staging any candidate bytes
def TestPrepFail(TmpPath: FilePath) -> None:
    Model = ReplaceData(MakeSpanModel(), metadata={"unexpected": True})
    Source = TmpPath / "Model.json"
    Target = TmpPath / "Absent.f3d"
    _ = Source.write_bytes(Model.to_json().encode())
    Refusal = RunPrepCli(TmpPath, "convert", str(Source), str(Target))
    assert Refusal.returncode == 1 and not Target.exists()
    assert not Refusal.stdout and "Traceback" not in Refusal.stderr
    assert set(TmpPath.iterdir()) == {Source}
