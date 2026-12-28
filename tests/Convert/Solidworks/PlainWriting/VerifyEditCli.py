from pathlib import Path as FilePath

from convert.api.ApiOpen import OpenDocument
from tests.Convert.Solidworks.PlainWriting.EditBossDepth import EditBossDepth
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot
from tests.Convert.Solidworks.PlainWriting.ReadEditCli import ReadEditCli
from tests.Convert.Solidworks.PlainWriting.WriteEditCli import WriteEditCli


# a single exclusive directory keeps both measured locators stable while each cli process starts without the preceding native file
def VerifyEditCli(
    Source: FilePath, Profile: str, Original: bytes, Expected: bytes
) -> None:
    Initial = KEditRoot / (Profile + "Reconstruction.json")
    Changed = KEditRoot / (Profile + "Edited.json")
    Requests = KEditRoot / "Requests"
    Before = OpenDocument(Requests / Initial.name)
    After = OpenDocument(Requests / Changed.name)
    Folder = FilePath(r"C:\KitEncoderRoundTrip")
    Target = Folder / "edited.SLDPRT"
    Restored = Folder / "reconstruction.SLDPRT"
    Reloaded = Source.parent / "Reloaded.json"
    assert Original != Expected
    Folder.mkdir()
    try:
        WriteEditCli(Source, Target, Changed, Expected)
        Source.unlink()
        ReadEditCli(Target, Reloaded, Changed, Expected)
        EditBossDepth(Reloaded, After, Before)
        WriteEditCli(Reloaded, Restored, Initial, Original)
        assert set(Folder.iterdir()) == {Restored}
        assert (
            OpenDocument(Restored, StrictMode=True).parameters[0].value
            == Before.parameters[0].value
        )
    finally:
        Target.unlink(missing_ok=True)
        Restored.unlink(missing_ok=True)
        Folder.rmdir()
